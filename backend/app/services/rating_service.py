"""
评分服务层。
"""
from typing import Any, Dict

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import movie_crud, rating_crud
from app.models.rating import Rating
from app.schemas.rating import RatingCreate


class RatingService:
    HIDDEN_PREFIX = "[\u5df2\u9690\u85cf]"
    APPROVED_PREFIX = "[\u5df2\u901a\u8fc7]"

    def _strip_review_prefix(self, comment: str | None) -> str:
        text = (comment or "").strip()
        if text.startswith(self.HIDDEN_PREFIX):
            return text[len(self.HIDDEN_PREFIX):].lstrip()
        if text.startswith(self.APPROVED_PREFIX):
            return text[len(self.APPROVED_PREFIX):].lstrip()
        return text

    async def create_rating(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        rating_data: RatingCreate
    ) -> Rating:
        movie = await movie_crud.get(db, rating_data.movie_id)
        if not movie:
            raise ValueError("电影不存在")

        rating = await rating_crud.create_or_update(db, user_id=user_id, obj_in=rating_data)
        await self._refresh_movie_avg_rating(db, rating_data.movie_id)
        return rating

    async def delete_rating(
        self,
        db: AsyncSession,
        *,
        rating_id: int,
        user_id: int
    ) -> None:
        rating = await rating_crud.get(db, rating_id)
        if not rating:
            raise ValueError("评分不存在")
        if rating.user_id != user_id:
            raise PermissionError("无权删除此评分")

        movie_id = rating.movie_id
        await rating_crud.delete(db, id=rating_id)
        await self._refresh_movie_avg_rating(db, movie_id)

    async def get_user_ratings_paginated(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        skip = (page - 1) * page_size
        total = await rating_crud.count_user_ratings(db, user_id=user_id)
        ratings = await rating_crud.get_user_ratings(
            db, user_id=user_id, skip=skip, limit=page_size, with_movie=True
        )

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
                "comment": self._strip_review_prefix(r.comment),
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
        page_size: int = 15,
        current_user_id: int | None = None,
        rating_filter: float | None = None,
        sort_by: str = "timestamp",
        sort_order: str = "desc"
    ) -> Dict[str, Any]:
        from sqlalchemy import and_, select

        from app.models.user_history import BehaviorType, UserHistory
        from app.services.comment_like_service import comment_like_service

        skip = (page - 1) * page_size
        normalized_sort_by = sort_by if sort_by in {"timestamp", "rating", "like_count"} else "timestamp"
        normalized_sort_order = sort_order.lower() if sort_order and sort_order.lower() in {"asc", "desc"} else "desc"

        ratings = await rating_crud.get_movie_public_ratings(
            db,
            movie_id=movie_id,
            skip=skip,
            limit=page_size,
            with_user=True,
            rating_filter=rating_filter,
            sort_by=normalized_sort_by,
            sort_order=normalized_sort_order
        )
        total = await rating_crud.count_movie_public_ratings(
            db,
            movie_id=movie_id,
            rating_filter=rating_filter
        )

        items = []
        for r in ratings:
            is_watched = False
            is_collected = False
            liked = False
            try:
                watch_stmt = select(UserHistory).where(
                    and_(
                        UserHistory.user_id == r.user_id,
                        UserHistory.movie_id == movie_id,
                        UserHistory.behavior_type == BehaviorType.WATCH
                    )
                )
                watch_result = await db.execute(watch_stmt)
                is_watched = watch_result.scalar_one_or_none() is not None

                collect_stmt = select(UserHistory).where(
                    and_(
                        UserHistory.user_id == r.user_id,
                        UserHistory.movie_id == movie_id,
                        UserHistory.behavior_type == BehaviorType.COLLECT
                    )
                )
                collect_result = await db.execute(collect_stmt)
                is_collected = collect_result.scalar_one_or_none() is not None

                if current_user_id:
                    liked = await comment_like_service.get_comment_like_status(
                        db, user_id=current_user_id, rating_id=r.id
                    )
            except Exception as e:
                print(f"Error getting user behavior: {e}")

            items.append({
                "id": r.id,
                "user_id": r.user_id,
                "username": f"用户{r.user_id}",
                "movie_id": r.movie_id,
                "rating": r.rating,
                "comment": self._strip_review_prefix(r.comment),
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
            "page_size": page_size,
            "rating_filter": rating_filter,
            "sort_by": normalized_sort_by,
            "sort_order": normalized_sort_order
        }

    async def get_user_rating_for_movie(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        movie_id: int
    ) -> Rating | None:
        return await rating_crud.get_user_rating_for_movie(db, user_id=user_id, movie_id=movie_id)

    async def get_rating_distribution(
        self,
        db: AsyncSession,
        *,
        movie_id: int
    ) -> dict:
        return await rating_crud.get_rating_distribution(db, movie_id=movie_id)

    async def _refresh_movie_avg_rating(
        self,
        db: AsyncSession,
        movie_id: int
    ) -> None:
        avg = await rating_crud.get_average_rating(db, movie_id=movie_id)
        if avg is None:
            avg = 0.0
        await movie_crud.update_avg_rating(db, movie_id=movie_id, avg_rating=avg)


rating_service = RatingService()
