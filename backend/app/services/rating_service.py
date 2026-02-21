"""
评分服务层。

处理评分相关的业务逻辑，协调 CRUD 操作。
"""
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import rating_crud, movie_crud
from app.models.rating import Rating
from app.schemas.rating import RatingCreate


class RatingService:
    """评分业务逻辑服务。"""

    async def create_rating(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        rating_data: RatingCreate
    ) -> Rating:
        """
        创建新评分，并刷新电影平均评分。

        业务规则：
        1. 验证电影存在
        2. 每次都创建新评分，允许用户多次评分
        3. 自动更新电影的平均评分

        Args:
            db: 数据库会话
            user_id: 用户 ID
            rating_data: 评分数据

        Returns:
            创建后的评分对象

        Raises:
            ValueError: 电影不存在时
        """
        # 1. 验证电影存在
        movie = await movie_crud.get(db, rating_data.movie_id)
        if not movie:
            raise ValueError("电影不存在")

        # 2. 创建或更新评分
        rating = await rating_crud.create_or_update(
            db, user_id=user_id, obj_in=rating_data
        )

        # 3. 更新电影平均评分
        await self._refresh_movie_avg_rating(db, rating_data.movie_id)

        return rating

    async def delete_rating(
        self,
        db: AsyncSession,
        *,
        rating_id: int,
        user_id: int
    ) -> None:
        """
        删除评分并刷新电影平均评分。

        业务规则：
        1. 验证评分存在
        2. 验证用户有权限删除（只能删除自己的评分）
        3. 删除后更新电影平均评分

        Args:
            db: 数据库会话
            rating_id: 评分 ID
            user_id: 用户 ID

        Raises:
            ValueError: 评分不存在时
            PermissionError: 用户无权限删除时
        """
        # 1. 验证评分存在
        rating = await rating_crud.get(db, rating_id)
        if not rating:
            raise ValueError("评分不存在")

        # 2. 验证权限
        if rating.user_id != user_id:
            raise PermissionError("无权删除此评分")

        movie_id = rating.movie_id

        # 3. 删除评分
        await rating_crud.delete(db, id=rating_id)

        # 4. 更新电影平均评分
        await self._refresh_movie_avg_rating(db, movie_id)

    async def get_user_ratings_paginated(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        获取用户的评分列表（分页）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            page: 页码（从1开始）
            page_size: 每页数量

        Returns:
            包含评分列表和分页信息的字典
        """
        skip = (page - 1) * page_size
        total = await rating_crud.count_user_ratings(db, user_id=user_id)
        ratings = await rating_crud.get_user_ratings(
            db, user_id=user_id, skip=skip, limit=page_size, with_movie=True
        )

        # 手动映射响应（与原API保持一致）
        items = []
        for r in ratings:
            movie_title = None
            movie_poster = None
            if r.movie:
                movie_title = r.movie.title_cn or r.movie.title_en
                movie_poster = r.movie.poster_image

            items.append({
                "id": r.id,
                "user_id": r.user_id,
                "movie_id": r.movie_id,
                "rating": r.rating,
                "comment": r.comment,
                "like_count": r.like_count,
                "timestamp": r.timestamp,
                "movie_title": movie_title,
                "movie_poster": movie_poster
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def get_movie_ratings_paginated(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        page: int = 1,
        page_size: int = 20,
        current_user_id: int = None
    ) -> Dict[str, Any]:
        """
        获取电影的评分列表（分页）。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
            page: 页码（从1开始）
            page_size: 每页数量
            current_user_id: 当前用户 ID（用于获取点赞状态）

        Returns:
            包含评分列表和分页信息的字典
        """
        from app.models.user_history import UserHistory, BehaviorType
        from sqlalchemy import select, and_
        from app.services.comment_like_service import comment_like_service

        skip = (page - 1) * page_size
        ratings = await rating_crud.get_movie_ratings(
            db, movie_id=movie_id, skip=skip, limit=page_size, with_user=True
        )

        # 计算总数
        total = await rating_crud.count_movie_ratings(db, movie_id=movie_id)

        # 手动映射响应，包含用户行为状态
        items = []
        for r in ratings:
            # 获取用户对该电影的行为状态
            is_watched = False
            is_collected = False
            liked = False
            try:
                # 检查是否已看
                watch_stmt = select(UserHistory).where(
                    and_(
                        UserHistory.user_id == r.user_id,
                        UserHistory.movie_id == movie_id,
                        UserHistory.behavior_type == BehaviorType.WATCH
                    )
                )
                watch_result = await db.execute(watch_stmt)
                is_watched = watch_result.scalar_one_or_none() is not None

                # 检查是否收藏
                collect_stmt = select(UserHistory).where(
                    and_(
                        UserHistory.user_id == r.user_id,
                        UserHistory.movie_id == movie_id,
                        UserHistory.behavior_type == BehaviorType.COLLECT
                    )
                )
                collect_result = await db.execute(collect_stmt)
                is_collected = collect_result.scalar_one_or_none() is not None

                # 检查是否已点赞（仅当提供了当前用户ID时）
                if current_user_id:
                    liked = await comment_like_service.get_comment_like_status(
                        db, user_id=current_user_id, rating_id=r.id
                    )
            except Exception as e:
                print(f"Error getting user behavior: {e}")

            items.append({
                "id": r.id,
                "user_id": r.user_id,
                "username": f"用户{r.user_id}",  # 简化处理，实际应该从用户表获取
                "movie_id": r.movie_id,
                "rating": r.rating,
                "comment": r.comment,
                "like_count": r.like_count,
                "timestamp": r.timestamp,
                "is_watched": is_watched,
                "is_collected": is_collected,
                "liked": liked
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def get_user_rating_for_movie(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        movie_id: int
    ) -> Rating | None:
        """
        获取用户对特定电影的评分。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            movie_id: 电影 ID

        Returns:
            评分对象或 None
        """
        return await rating_crud.get_user_rating_for_movie(
            db, user_id=user_id, movie_id=movie_id
        )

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
        return await rating_crud.get_rating_distribution(db, movie_id=movie_id)

    async def _refresh_movie_avg_rating(
        self,
        db: AsyncSession,
        movie_id: int
    ) -> None:
        """
        刷新电影的平均评分。

        从所有评分中计算平均值并更新到电影表。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
        """
        avg = await rating_crud.get_average_rating(db, movie_id=movie_id)
        if avg is None:
            avg = 0.0
        await movie_crud.update_avg_rating(db, movie_id=movie_id, avg_rating=avg)


# 单例实例
rating_service = RatingService()
