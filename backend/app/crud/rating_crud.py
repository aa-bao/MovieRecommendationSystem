"""
评分 CRUD 操作。
"""
from typing import List, Optional, Set
from sqlalchemy import select, and_, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.rating import Rating
from app.schemas.rating import RatingCreate, RatingUpdate


class CRUDRating(CRUDBase[Rating, RatingCreate, RatingUpdate]):
    """评分的 CRUD 操作。"""

    async def get_user_rating_for_movie(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        movie_id: int
    ) -> Optional[Rating]:
        """
        获取用户对特定电影的评分。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            movie_id: 电影 ID

        Returns:
            评分对象或 None（如果找到多条记录，返回最新的）
        """
        stmt = select(Rating).where(
            and_(
                Rating.user_id == user_id,
                Rating.movie_id == movie_id
            )
        ).order_by(desc(Rating.timestamp)).limit(1)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_ratings(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        with_movie: bool = True
    ) -> List[Rating]:
        """
        获取用户的所有评分（分页）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            skip: 跳过的记录数
            limit: 返回的记录数限制
            with_movie: 是否预加载电影信息

        Returns:
            评分列表
        """
        stmt = select(Rating).where(Rating.user_id == user_id)

        if with_movie:
            stmt = stmt.options(selectinload(Rating.movie))

        stmt = stmt.order_by(desc(Rating.id)).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_movie_ratings(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        skip: int = 0,
        limit: int = 20,
        with_user: bool = False
    ) -> List[Rating]:
        """
        获取电影的所有评分（分页）。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
            skip: 跳过的记录数
            limit: 返回的记录数限制
            with_user: 是否预加载用户信息

        Returns:
            评分列表
        """
        stmt = select(Rating).where(Rating.movie_id == movie_id)

        if with_user:
            from sqlalchemy.orm import selectinload
            stmt = stmt.options(selectinload(Rating.user))

        stmt = stmt.offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_movie_public_ratings(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        skip: int = 0,
        limit: int = 20,
        with_user: bool = False,
        rating_filter: Optional[float] = None,
        sort_by: str = "timestamp",
        sort_order: str = "desc",
    ) -> List[Rating]:
        """
        获取电影公开可见评分（仅通过审核，分页）。
        """
        stmt = select(Rating).where(
            and_(
                Rating.movie_id == movie_id,
                Rating.is_approved.is_(True)
            )
        )

        if rating_filter is not None:
            stmt = stmt.where(Rating.rating == rating_filter)

        if with_user:
            stmt = stmt.options(selectinload(Rating.user))

        sort_column_map = {
            "timestamp": Rating.timestamp,
            "rating": Rating.rating,
            "like_count": Rating.like_count,
        }
        sort_column = sort_column_map.get(sort_by, Rating.timestamp)
        sort_expr = asc(sort_column) if sort_order.lower() == "asc" else desc(sort_column)
        stmt = stmt.order_by(sort_expr, desc(Rating.id)).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def count_user_ratings(self, db: AsyncSession, *, user_id: int) -> int:
        """
        统计用户的评分总数。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            评分总数
        """
        stmt = select(func.count()).where(Rating.user_id == user_id)
        result = await db.execute(stmt)
        return result.scalar()

    async def count_movie_ratings(self, db: AsyncSession, *, movie_id: int) -> int:
        """
        统计电影的评分总数。

        Args:
            db: 数据库会话
            movie_id: 电影 ID

        Returns:
            评分总数
        """
        stmt = select(func.count()).where(Rating.movie_id == movie_id)
        result = await db.execute(stmt)
        return result.scalar()

    async def count_movie_public_ratings(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        rating_filter: Optional[float] = None,
    ) -> int:
        """
        统计电影公开可见评分总数（仅通过审核）。
        """
        stmt = select(func.count()).where(
            and_(
                Rating.movie_id == movie_id,
                Rating.is_approved.is_(True)
            )
        )
        if rating_filter is not None:
            stmt = stmt.where(Rating.rating == rating_filter)
        result = await db.execute(stmt)
        return result.scalar()

    async def get_average_rating(self, db: AsyncSession, *, movie_id: int) -> Optional[float]:
        """
        计算电影的平均评分。

        Args:
            db: 数据库会话
            movie_id: 电影 ID

        Returns:
            平均评分或 None
        """
        stmt = select(func.avg(Rating.rating)).where(Rating.movie_id == movie_id)
        result = await db.execute(stmt)
        return result.scalar()

    async def get_watched_movie_ids(self, db: AsyncSession, *, user_id: int) -> Set[int]:
        """
        获取用户已评分的电影 ID 集合。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            电影 ID 集合
        """
        stmt = select(Rating.movie_id).where(Rating.user_id == user_id)
        result = await db.execute(stmt)
        return {row[0] for row in result.all()}

    async def get_rating_distribution(
        self,
        db: AsyncSession,
        *,
        movie_id: int
    ) -> dict:
        """
        获取电影的评分分布统计。

        Args:
            db: 数据库会话
            movie_id: 电影 ID

        Returns:
            包含各星级评分百分比和总数的字典
        """
        # 获取总评分数
        total_stmt = select(func.count()).where(Rating.movie_id == movie_id)
        total_result = await db.execute(total_stmt)
        total = total_result.scalar() or 0

        if total == 0:
            return {
                "total": 0,
                "five_star_percent": 0,
                "four_star_percent": 0,
                "three_star_percent": 0,
                "two_star_percent": 0,
                "one_star_percent": 0
            }

        # 获取各星级数量
        distribution = {}
        for stars in range(1, 6):
            stmt = select(func.count()).where(
                and_(
                    Rating.movie_id == movie_id,
                    Rating.rating == stars
                )
            )
            result = await db.execute(stmt)
            count = result.scalar() or 0
            distribution[stars] = (count / total) * 100

        return {
            "total": total,
            "five_star_percent": round(distribution.get(5, 0), 1),
            "four_star_percent": round(distribution.get(4, 0), 1),
            "three_star_percent": round(distribution.get(3, 0), 1),
            "two_star_percent": round(distribution.get(2, 0), 1),
            "one_star_percent": round(distribution.get(1, 0), 1)
        }

    async def create_or_update(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: RatingCreate
    ) -> Rating:
        """
        创建新评分（每次都创建新的评分记录）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 创建数据

        Returns:
            创建后的评分对象
        """
        # 每次都创建新评分，允许用户多次评分
        import time
        db_obj = Rating(
            user_id=user_id,
            movie_id=obj_in.movie_id,
            rating=obj_in.rating,
            comment=obj_in.comment or "",
            is_approved=True,
            timestamp=int(time.time())
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


# 单例实例
rating_crud = CRUDRating(Rating)
