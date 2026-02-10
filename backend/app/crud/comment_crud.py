"""
评论 CRUD 操作。
"""
from typing import List, Optional
from sqlalchemy import select, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


class CRUDComment(CRUDBase[Comment, CommentCreate, CommentUpdate]):
    """评论的 CRUD 操作。"""

    async def get_user_comments(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        with_movie: bool = True
    ) -> List[Comment]:
        """
        获取用户的所有评论（分页）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            skip: 跳过的记录数
            limit: 返回的记录数限制
            with_movie: 是否预加载电影信息

        Returns:
            评论列表
        """
        stmt = select(Comment).where(Comment.user_id == user_id)

        if with_movie:
            stmt = stmt.options(selectinload(Comment.movie))

        stmt = stmt.order_by(desc(Comment.create_time)).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_movie_comments(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        skip: int = 0,
        limit: int = 20,
        with_user: bool = True
    ) -> List[Comment]:
        """
        获取电影的所有评论（分页）。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
            skip: 跳过的记录数
            limit: 返回的记录数限制
            with_user: 是否预加载用户信息

        Returns:
            评论列表
        """
        stmt = select(Comment).where(Comment.movie_id == movie_id)

        if with_user:
            stmt = stmt.options(selectinload(Comment.user))

        stmt = stmt.order_by(desc(Comment.create_time)).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def count_user_comments(self, db: AsyncSession, *, user_id: int) -> int:
        """
        统计用户的评论总数。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            评论总数
        """
        stmt = select(func.count()).where(Comment.user_id == user_id)
        result = await db.execute(stmt)
        return result.scalar()

    async def count_movie_comments(self, db: AsyncSession, *, movie_id: int) -> int:
        """
        统计电影的评论总数。

        Args:
            db: 数据库会话
            movie_id: 电影 ID

        Returns:
            评论总数
        """
        stmt = select(func.count()).where(Comment.movie_id == movie_id)
        result = await db.execute(stmt)
        return result.scalar()

    async def get_user_comment_for_movie(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        movie_id: int
    ) -> Optional[Comment]:
        """
        获取用户对特定电影的评论。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            movie_id: 电影 ID

        Returns:
            评论对象或 None
        """
        stmt = select(Comment).where(
            and_(
                Comment.user_id == user_id,
                Comment.movie_id == movie_id
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_comment(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: CommentCreate
    ) -> Comment:
        """
        创建新评论。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 创建数据

        Returns:
            创建的评论对象
        """
        db_obj = Comment(
            user_id=user_id,
            movie_id=obj_in.movie_id,
            content=obj_in.content,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


# 单例实例
comment_crud = CRUDComment(Comment)
