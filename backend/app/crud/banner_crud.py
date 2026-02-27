"""
轮播图 CRUD 操作。
"""
from typing import List, Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.banner import Banner
from app.models.movie import Movie
from app.schemas.banner import BannerCreate, BannerUpdate


class CRUDBanner(CRUDBase[Banner, BannerCreate, BannerUpdate]):
    """轮播图的 CRUD 操作。"""

    async def get_by_movie_id(
        self,
        db: AsyncSession,
        *,
        movie_id: int
    ) -> Optional[Banner]:
        """
        根据电影ID获取轮播图记录。

        Args:
            db: 数据库会话
            movie_id: 电影ID

        Returns:
            轮播图对象或 None
        """
        stmt = select(Banner).where(Banner.movie_id == movie_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_banners(
        self,
        db: AsyncSession,
        *,
        limit: int = 10
    ) -> List[Banner]:
        """
        获取启用的轮播图列表（用于首页展示）。

        Args:
            db: 数据库会话
            limit: 返回数量限制

        Returns:
            轮播图列表
        """
        from sqlalchemy.orm import joinedload

        stmt = select(Banner).options(joinedload(Banner.movie)).where(
            Banner.is_active == True
        ).order_by(
            Banner.banner_order.asc(),
            Banner.id.desc()
        ).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_multi_with_movie_info(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None
    ) -> List[Banner]:
        """
        获取轮播图列表并包含电影信息（使用预加载）。

        Args:
            db: 数据库会话
            skip: 跳过的记录数
            limit: 返回的记录数限制
            is_active: 筛选启用/禁用状态

        Returns:
            轮播图列表（包含电影信息）
        """
        from sqlalchemy.orm import joinedload

        stmt = select(Banner).options(joinedload(Banner.movie))

        if is_active is not None:
            stmt = stmt.where(Banner.is_active == is_active)

        stmt = stmt.order_by(
            Banner.banner_order.asc(),
            Banner.id.desc()
        ).offset(skip).limit(limit)

        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def count(
        self,
        db: AsyncSession,
        *,
        is_active: Optional[bool] = None
    ) -> int:
        """
        统计轮播图数量。

        Args:
            db: 数据库会话
            is_active: 筛选启用/禁用状态

        Returns:
            轮播图总数
        """
        stmt = select(func.count()).select_from(Banner)

        if is_active is not None:
            stmt = stmt.where(Banner.is_active == is_active)

        result = await db.execute(stmt)
        return result.scalar()

    async def reorder_banners(
        self,
        db: AsyncSession,
        *,
        banner_ids: List[int]
    ) -> None:
        """
        批量更新轮播图排序。

        Args:
            db: 数据库会话
            banner_ids: 按新顺序排列的轮播图ID列表
        """
        for idx, banner_id in enumerate(banner_ids):
            banner = await self.get(db, banner_id)
            if banner:
                banner.banner_order = idx

        await db.commit()


# 单例实例
banner_crud = CRUDBanner(Banner)
