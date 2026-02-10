"""
评论服务层。

处理评论相关的业务逻辑，协调 CRUD 操作。
"""
from typing import Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import comment_crud, movie_crud
from app.models.comment import Comment
from app.schemas.comment import CommentCreate


class CommentService:
    """评论业务逻辑服务。"""

    async def create_comment(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: CommentCreate
    ) -> Comment:
        """
        创建新评论。

        业务规则：
        1. 验证电影存在
        2. 创建评论

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 创建数据

        Returns:
            创建的评论对象

        Raises:
            ValueError: 电影不存在时
        """
        # 验证电影存在
        movie = await movie_crud.get(db, obj_in.movie_id)
        if not movie:
            raise ValueError("电影不存在")

        # 创建评论
        return await comment_crud.create_comment(
            db, user_id=user_id, obj_in=obj_in
        )

    async def get_movie_comments_paginated(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        获取电影的评论列表（分页）。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
            page: 页码（从1开始）
            page_size: 每页数量

        Returns:
            包含评论列表和分页信息的字典
        """
        skip = (page - 1) * page_size
        total = await comment_crud.count_movie_comments(db, movie_id=movie_id)
        comments = await comment_crud.get_movie_comments(
            db, movie_id=movie_id, skip=skip, limit=page_size, with_user=True
        )

        return {
            "items": comments,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def get_user_comments_paginated(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        获取用户的评论列表（分页）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            page: 页码（从1开始）
            page_size: 每页数量

        Returns:
            包含评论列表和分页信息的字典
        """
        skip = (page - 1) * page_size
        total = await comment_crud.count_user_comments(db, user_id=user_id)
        comments = await comment_crud.get_user_comments(
            db, user_id=user_id, skip=skip, limit=page_size, with_movie=True
        )

        return {
            "items": comments,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def delete_comment(
        self,
        db: AsyncSession,
        *,
        comment_id: int,
        user_id: int
    ) -> None:
        """
        删除评论。

        业务规则：
        1. 验证评论存在
        2. 验证用户有权限删除（只能删除自己的评论）

        Args:
            db: 数据库会话
            comment_id: 评论 ID
            user_id: 用户 ID

        Raises:
            ValueError: 评论不存在时
            PermissionError: 用户无权限删除时
        """
        comment = await comment_crud.get(db, comment_id)
        if not comment:
            raise ValueError("评论不存在")

        if comment.user_id != user_id:
            raise PermissionError("无权删除此评论")

        await comment_crud.delete(db, id=comment_id)

    async def update_comment(
        self,
        db: AsyncSession,
        *,
        comment_id: int,
        user_id: int,
        content: str
    ) -> Comment:
        """
        更新评论内容。

        业务规则：
        1. 验证评论存在
        2. 验证用户有权限修改（只能修改自己的评论）
        3. 更新内容

        Args:
            db: 数据库会话
            comment_id: 评论 ID
            user_id: 用户 ID
            content: 新的评论内容

        Returns:
            更新后的评论对象

        Raises:
            ValueError: 评论不存在时
            PermissionError: 用户无权限修改时
        """
        comment = await comment_crud.get(db, comment_id)
        if not comment:
            raise ValueError("评论不存在")

        if comment.user_id != user_id:
            raise PermissionError("无权修改此评论")

        return await comment_crud.update(
            db, db_obj=comment, obj_in={"content": content}
        )


# 单例实例
comment_service = CommentService()
