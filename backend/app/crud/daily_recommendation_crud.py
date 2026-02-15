"""
每日推荐缓存 CRUD 操作。
"""
from datetime import date
from typing import List, Optional
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.daily_recommendation import DailyRecommendation
from app.models.movie import Movie
from app.schemas.recommendation import RecommendationResponse


class CRUDDailyRecommendation(CRUDBase[DailyRecommendation, None, None]):
    """每日推荐缓存的 CRUD 操作。"""

    async def get_user_recommendations(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        limit: int = 10,
        recommendation_date: Optional[date] = None
    ) -> List[RecommendationResponse]:
        """
        获取用户的推荐（从缓存表）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            limit: 返回数量限制
            recommendation_date: 推荐日期（默认最新）

        Returns:
            推荐响应列表
        """
        # 获取最新的推荐
        stmt = (
            select(DailyRecommendation, Movie)
            .join(Movie, DailyRecommendation.movie_id == Movie.id)
            .where(DailyRecommendation.user_id == user_id)
            .where(DailyRecommendation.rank <= limit)
        )

        if recommendation_date:
            stmt = stmt.where(DailyRecommendation.recommendation_date == recommendation_date)
        else:
            # 如果没有指定日期，获取最新的
            subq = (
                select(func.max(DailyRecommendation.recommendation_date))
                .where(DailyRecommendation.user_id == user_id)
                .scalar_subquery()
            )
            stmt = stmt.where(DailyRecommendation.recommendation_date == subq)

        stmt = stmt.order_by(DailyRecommendation.rank)
        result = await db.execute(stmt)
        rows = result.all()

        if not rows:
            return []

        recommendations = []
        for daily_rec, movie in rows:
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=daily_rec.predicted_score,
                reason=f"基于 {daily_rec.recommendation_date} 的智能推荐",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)

        return recommendations

    async def batch_create(
        self,
        db: AsyncSession,
        *,
        recommendations: List[dict]
    ) -> int:
        """
        批量创建推荐记录。

        Args:
            db: 数据库会话
            recommendations: 推荐数据列表

        Returns:
            创建的记录数
        """
        count = 0
        for rec_data in recommendations:
            db_obj = DailyRecommendation(**rec_data)
            db.add(db_obj)
            count += 1

        await db.commit()
        return count

    async def delete_user_recommendations(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        recommendation_date: Optional[date] = None
    ) -> int:
        """
        删除用户的推荐记录。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            recommendation_date: 推荐日期（None 则删除所有）

        Returns:
            删除的记录数
        """
        from sqlalchemy import delete as delete_stmt

        stmt = delete_stmt(DailyRecommendation).where(DailyRecommendation.user_id == user_id)

        if recommendation_date:
            stmt = stmt.where(DailyRecommendation.recommendation_date == recommendation_date)

        result = await db.execute(stmt)
        await db.commit()
        return result.rowcount

    async def get_cache_info(
        self,
        db: AsyncSession
    ) -> List[dict]:
        """
        获取缓存信息（管理员用）。

        Args:
            db: 数据库会话

        Returns:
            缓存信息列表
        """
        stmt = select(
            func.max(DailyRecommendation.recommendation_date).label('latest_date'),
            DailyRecommendation.model_version,
            func.count(DailyRecommendation.id).label('total_count')
        ).group_by(DailyRecommendation.model_version)

        result = await db.execute(stmt)
        rows = result.all()

        return [
            {
                "latest_date": str(row.latest_date),
                "model_version": row.model_version,
                "total_count": row.total_count
            }
            for row in rows
        ]

    async def clear_cache(
        self,
        db: AsyncSession,
        *,
        before_date: Optional[date] = None
    ) -> int:
        """
        清理过期缓存。

        Args:
            db: 数据库会话
            before_date: 清理此日期之前的缓存

        Returns:
            清理的记录数
        """
        from sqlalchemy import delete as delete_stmt

        stmt = delete_stmt(DailyRecommendation)
        if before_date:
            stmt = stmt.where(DailyRecommendation.recommendation_date < before_date)

        result = await db.execute(stmt)
        await db.commit()
        return result.rowcount


# 单例实例
daily_recommendation_crud = CRUDDailyRecommendation(DailyRecommendation)
