"""
推荐引擎。
加载 SVD 模型并生成个性化推荐。
"""
import os
from typing import List, Optional

# surprise 是可选依赖
try:
    from surprise import dump
    SURPRISE_AVAILABLE = True
except ImportError:
    SURPRISE_AVAILABLE = False
    dump = None

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.recommendation import Recommendation
from app.schemas.recommendation import RecommendationResponse


class RecommendationEngine:
    """
    基于 SVD 的推荐引擎。

    处理 SVD 模型加载和个性化推荐生成。
    支持冷启动场景，回退到热门电影推荐。
    """

    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self._loaded = False

    async def initialize(self) -> None:
        """从磁盘加载 SVD 模型。"""
        # 如果强制重载或者尚未加载
        if not self._loaded:
            await self.reload_model()

    async def reload_model(self) -> None:
        """重新加载模型（用于初始化或模型更新后）。"""
        if not SURPRISE_AVAILABLE:
            print("警告: scikit-surprise 未安装，个性化推荐功能不可用")
            print("请使用 Python 3.11 或更早版本，或运行: pip install scikit-surprise")
            self._loaded = True
            return

        if not os.path.exists(self.model_path):
            print(f"警告: SVD 模型未找到: {self.model_path}")
            self._loaded = True
            return

        print(f"正在从 {self.model_path} 加载 SVD 模型...")
        try:
            _, self.model = dump.load(self.model_path)
            self._loaded = True
            print("SVD 模型加载成功")
        except Exception as e:
            print(f"SVD 模型加载失败: {e}")
            self._loaded = True

    def _ensure_loaded(self) -> None:
        """确保模型已加载。"""
        if not self._loaded:
            raise RuntimeError("SVD 模型未加载。请先调用 initialize() 方法。")

    async def get_user_rating_count(self, session: AsyncSession, user_id: int) -> int:
        """获取用户的评分数量。"""
        stmt = select(Rating).where(Rating.user_id == user_id)
        result = await session.execute(stmt)
        return len(result.all())

    async def get_watched_movies(self, session: AsyncSession, user_id: int) -> set[int]:
        """获取用户已观看电影的 ID 集合。"""
        stmt = select(Rating.movie_id).where(Rating.user_id == user_id)
        result = await session.execute(stmt)
        return set(row[0] for row in result.all())

    async def get_all_movies(self, session: AsyncSession) -> dict[int, Movie]:
        """获取数据库中所有电影。"""
        stmt = select(Movie)
        result = await session.execute(stmt)
        movies = result.scalars().all()
        return {movie.id: movie for movie in movies}

    async def get_popular_movies(
        self,
        session: AsyncSession,
        limit: int = 10,
    ) -> List[RecommendationResponse]:
        """
        获取热门电影用于冷启动用户。

        返回按平均评分排序的电影（评分数量用于打破平局）。

        参数:
            session: 异步数据库会话
            limit: 返回的最大推荐数量

        返回:
            推荐响应列表
        """
        # 获取带有平均评分数据的电影
        # 为简单起见，我们使用 movies 表中的 avg_rating
        stmt = select(Movie).order_by(Movie.avg_rating.desc()).limit(limit)
        result = await session.execute(stmt)
        movies = result.scalars().all()

        recommendations = []
        for movie in movies:
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=None,
                reason="基于全局评分的热门电影",
                avg_rating=movie.avg_rating,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)

        return recommendations

    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: int,
        n: int = 10,
    ) -> List[RecommendationResponse]:
        """
        为用户生成个性化推荐。

        参数:
            session: 异步数据库会话
            user_id: 用户 ID
            n: 返回的推荐数量

        返回:
            推荐响应列表
        """
        # 如果 SVD 模型不可用或未加载，返回热门电影
        if not SURPRISE_AVAILABLE or self.model is None:
            return await self.get_popular_movies(session, n)

        # 检查用户是否有足够的评分
        rating_count = await self.get_user_rating_count(session, user_id)

        if rating_count < settings.min_ratings_for_recommendation:
            # 冷启动：返回热门电影
            return await self.get_popular_movies(session, n)

        # 获取已观看电影
        watched = await self.get_watched_movies(session, user_id)

        # 获取所有电影
        all_movies = await self.get_all_movies(session)

        # 预测未观看电影的评分
        predictions = []
        for movie_id, movie in all_movies.items():
            if movie_id not in watched:
                try:
                    # SVD 模型需要字符串类型的 ID
                    pred = self.model.predict(str(user_id), str(movie_id))
                    predictions.append((movie_id, pred.est, movie))
                except Exception:
                    # 预测失败则跳过
                    continue

        # 按预测评分排序
        predictions.sort(key=lambda x: x[1], reverse=True)

        # 返回前 N 个
        recommendations = []
        for movie_id, predicted_score, movie in predictions[:n]:
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=round(predicted_score, 2),
                reason="基于您的观看历史",
                avg_rating=movie.avg_rating,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)

        return recommendations


# 全局推荐引擎实例
recommendation_engine = RecommendationEngine(settings.svd_model_path)
