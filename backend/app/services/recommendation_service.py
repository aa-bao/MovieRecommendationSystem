"""
推荐服务层。

协调推荐逻辑，处理缓存策略和回退机制。
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.recommendation import recommendation_engine
from app.crud import movie_crud
from app.crud.daily_recommendation_crud import daily_recommendation_crud
from app.models.user import User
from app.schemas.recommendation import RecommendationResponse


class RecommendationService:
    """
    推荐业务逻辑服务。

    职责：
    1. 协调不同推荐策略的优先级
    2. 处理缓存和实时推荐之间的回退逻辑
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
           a. 尝试从缓存表（daily_recommendations）读取
           b. 缓存为空，尝试实时预测
           c. 实时预测失败，回退到热门推荐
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

        # 已认证用户：尝试缓存 → 实时 → 热门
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
        return await recommendation_engine.get_popular_movies(db, limit=n)

    async def get_cache_status(
        self,
        db: AsyncSession
    ) -> dict:
        """
        获取推荐缓存状态（管理员用）。

        Args:
            db: 数据库会话

        Returns:
            缓存状态信息
        """
        cache_info = await daily_recommendation_crud.get_cache_info(db)
        return {
            "cache_info": cache_info,
            "status": "ok" if cache_info else "empty"
        }

    async def _get_authenticated_user_recommendations(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        n: int
    ) -> List[RecommendationResponse]:
        """
        获取已认证用户的推荐（内部方法）。

        实现多级回退策略：
        1. 缓存表
        2. 实时预测
        3. 热门电影

        Args:
            db: 数据库会话
            user_id: 用户 ID
            n: 推荐数量

        Returns:
            推荐响应列表
        """
        # 尝试从缓存读取
        try:
            cached = await daily_recommendation_crud.get_user_recommendations(
                db, user_id=user_id, limit=n
            )
            if cached:
                return cached
        except Exception:
            # 缓存读取失败，继续尝试实时预测
            pass

        # 缓存为空或失败，尝试实时预测
        try:
            real_time = await recommendation_engine.get_recommendations(
                db, user_id=user_id, n=n
            )
            if real_time:
                return real_time
        except Exception:
            # 实时预测失败，回退到热门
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
