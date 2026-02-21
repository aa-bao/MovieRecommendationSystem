"""
评论点赞 CRUD 操作。
"""
from typing import Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.comment_like import CommentLike


class CRUDCommentLike(CRUDBase[CommentLike, None, None]):
    """评论点赞的 CRUD 操作。"""

    async def get_like_status(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        rating_id: int
    ) -> Optional[CommentLike]:
        """
        获取用户对评论的点赞状态。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            rating_id: 评论 ID

        Returns:
            评论点赞对象或 None
        """
        stmt = select(CommentLike).where(
            and_(
                CommentLike.user_id == user_id,
                CommentLike.rating_id == rating_id
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_comment_like_count(
        self,
        db: AsyncSession,
        *,
        rating_id: int
    ) -> int:
        """
        获取评论的点赞数。

        Args:
            db: 数据库会话
            rating_id: 评论 ID

        Returns:
            点赞数
        """
        stmt = select(CommentLike).where(CommentLike.rating_id == rating_id)
        result = await db.execute(stmt)
        return len(result.scalars().all())


# 单例实例
comment_like_crud = CRUDCommentLike(CommentLike)
