"""
电影 CRUD 操作。
"""
from typing import List, Optional
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.movie import Movie
from app.schemas.movie import MovieCreate, MovieUpdate


class CRUDMovie(CRUDBase[Movie, MovieCreate, MovieUpdate]):
    """电影的 CRUD 操作。"""

    async def get_by_title(
        self,
        db: AsyncSession,
        *,
        title_cn: Optional[str] = None,
        title_en: Optional[str] = None
    ) -> Optional[Movie]:
        """
        根据标题查找电影。

        Args:
            db: 数据库会话
            title_cn: 中文标题
            title_en: 英文标题

        Returns:
            电影对象或 None
        """
        if not title_cn and not title_en:
            return None

        conditions = []
        if title_cn:
            conditions.append(Movie.title_cn == title_cn)
        if title_en:
            conditions.append(Movie.title_en == title_en)

        stmt = select(Movie).where(or_(*conditions))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_popular(
        self,
        db: AsyncSession,
        *,
        limit: int = 10,
        min_ratings: int = 5
    ) -> List[Movie]:
        """
        获取热门电影（按平均评分排序）。

        Args:
            db: 数据库会话
            limit: 返回数量限制
            min_ratings: 最小评分数过滤

        Returns:
            电影列表
        """
        # 使用 JSON 字段中的 average_rating 进行排序
        from sqlalchemy import func
        stmt = select(Movie).order_by(func.json_extract(Movie.rating, "$.average_rating").desc()).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_all(self, db: AsyncSession, *, limit: int = None) -> List[Movie]:
        """
        获取所有电影。

        Args:
            db: 数据库会话
            limit: 返回数量限制

        Returns:
            电影列表
        """
        stmt = select(Movie)
        if limit:
            stmt = stmt.limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def search(
        self,
        db: AsyncSession,
        *,
        keyword: str,
        limit: int = 20
    ) -> List[Movie]:
        """
        搜索电影（标题或描述）。

        Args:
            db: 数据库会话
            keyword: 搜索关键词
            limit: 返回数量限制

        Returns:
            电影列表
        """
        stmt = select(Movie).where(
            or_(
                Movie.title_cn.ilike(f"%{keyword}%"),
                Movie.title_en.ilike(f"%{keyword}%"),
                Movie.description.ilike(f"%{keyword}%")
            )
        ).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_category(
        self,
        db: AsyncSession,
        *,
        category_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Movie]:
        """
        根据分类获取电影。

        Args:
            db: 数据库会话
            category_id: 分类 ID
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            电影列表
        """
        from app.models.category import movie_category

        stmt = select(Movie).join(
            movie_category,
            Movie.id == movie_category.c.movie_id
        ).where(
            movie_category.c.category_id == category_id
        ).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update_avg_rating(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        avg_rating: float
    ) -> Optional[Movie]:
        """
        更新电影的平均评分。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
            avg_rating: 新的平均评分

        Returns:
            更新后的电影对象或 None
        """
        movie = await self.get(db, movie_id)
        if movie:
            # 更新 rating 字段中的 average_rating
            if movie.rating is None:
                movie.rating = {}
            movie.rating['average_rating'] = round(float(avg_rating), 2)
            await db.commit()
            await db.refresh(movie)
        return movie


# 需要添加 AsyncSession 导入
from sqlalchemy.ext.asyncio import AsyncSession

# 单例实例
movie_crud = CRUDMovie(Movie)
