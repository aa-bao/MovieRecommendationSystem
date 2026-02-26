"""
推荐服务层。

协调推荐逻辑。
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.recommendation import (
    recommendation_engine,
    ncf_recommendation_engine,
    ncf_optimized_recommendation_engine,
    stacking_recommendation_engine  # 引入效果最好的stacking模型
)
from app.crud import movie_crud
from app.models.user import User
from app.schemas.recommendation import RecommendationResponse


class RecommendationService:
    """
    推荐业务逻辑服务。

    职责：
    1. 协调不同推荐策略的优先级
    2. 处理实时推荐和回退机制
    3. 为匿名用户提供热门电影推荐
    """

    async def get_recommendations(
        self,
        db: AsyncSession,
        *,
        user: Optional[User],
        n: int = 10
    ) -> List[RecommendationResponse]:
        """
        获取个性化推荐。

        推荐策略优先级：
        1. 已认证用户：
           a. 尝试使用效果最好的Stacking集成模型进行推荐
           b. Stacking模型失败，回退到热门推荐
        2. 匿名用户：直接返回热门电影

        Args:
            db: 数据库会话
            user: 当前用户（可能为 None）
            n: 推荐数量

        Returns:
            推荐响应列表
        """
        # 匿名用户：返回热门电影
        if user is None:
            return await self._get_popular_movies(db, n=n)

        # 已认证用户：尝试Stacking模型 → 热门
        return await self._get_authenticated_user_recommendations(
            db, user_id=user.id, n=n
        )

    async def get_popular_movies(
        self,
        db: AsyncSession,
        *,
        n: int = 10
    ) -> List[RecommendationResponse]:
        """
        获取热门电影推荐（冷启动回退）。

        Args:
            db: 数据库会话
            n: 返回数量

        Returns:
            推荐响应列表
        """
        return await stacking_recommendation_engine.get_popular_movies(db, limit=n)

    async def _get_authenticated_user_recommendations(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        n: int
    ) -> List[RecommendationResponse]:
        """
        获取已认证用户的推荐（内部方法）。

        实现回退策略：
        1. 使用效果最好的Stacking集成模型进行实时预测
        2. Stacking模型失败，回退到热门电影

        Args:
            db: 数据库会话
            user_id: 用户 ID
            n: 推荐数量

        Returns:
            推荐响应列表
        """
        # 尝试使用Stacking集成模型进行实时预测（效果最好的模型）
        try:
            real_time = await stacking_recommendation_engine.get_recommendations(
                db, user_id=user_id, n=n
            )
            if real_time:
                return real_time
        except Exception as e:
            print(f"Stacking模型推荐失败: {e}")
            # Stacking模型失败，回退到热门
            pass

        # 最终回退：热门推荐
        return await self._get_popular_movies(db, n=n)

    async def _get_popular_movies(
        self,
        db: AsyncSession,
        *,
        n: int
    ) -> List[RecommendationResponse]:
        """
        内部方法：获取热门电影。

        Args:
            db: 数据库会话
            n: 返回数量

        Returns:
            推荐响应列表
        """
        movies = await movie_crud.get_popular(db, limit=n)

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
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)

        return recommendations


# 单例实例
recommendation_service = RecommendationService()
