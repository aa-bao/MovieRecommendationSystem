"""
评论点赞服务层。

处理评论点赞相关的业务逻辑，协调 CRUD 操作。
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.comment_like_crud import comment_like_crud
from app.crud.rating_crud import rating_crud
from app.models.comment_like import CommentLike


class CommentLikeService:
    """评论点赞业务逻辑服务。"""

    async def toggle_comment_like(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        rating_id: int
    ) -> bool:
        """
        切换评论的点赞状态。

        如果用户已点赞，则取消点赞；如果未点赞，则添加点赞。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            rating_id: 评论 ID

        Returns:
            点赞后的状态（True 表示已点赞，False 表示已取消点赞）
        """
        # 检查用户是否已点赞
        existing_like = await comment_like_crud.get_like_status(
            db, user_id=user_id, rating_id=rating_id
        )

        if existing_like:
            # 已点赞，取消点赞
            await comment_like_crud.delete(db, id=existing_like.id)
            # 减少评论的点赞计数
            rating = await rating_crud.get(db, id=rating_id)
            if rating:
                await rating_crud.update(db, db_obj=rating, obj_in={"like_count": rating.like_count - 1})
            return False
        else:
            # 未点赞，添加点赞
            await comment_like_crud.create(db, obj_in={
                "user_id": user_id,
                "rating_id": rating_id
            })
            # 增加评论的点赞计数
            rating = await rating_crud.get(db, id=rating_id)
            if rating:
                await rating_crud.update(db, db_obj=rating, obj_in={"like_count": rating.like_count + 1})
            return True

    async def get_comment_like_status(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        rating_id: int
    ) -> bool:
        """
        获取用户对评论的点赞状态。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            rating_id: 评论 ID

        Returns:
            是否已点赞
        """
        existing_like = await comment_like_crud.get_like_status(
            db, user_id=user_id, rating_id=rating_id
        )
        return existing_like is not None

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
        return await comment_like_crud.get_comment_like_count(db, rating_id=rating_id)


# 单例实例
comment_like_service = CommentLikeService()
