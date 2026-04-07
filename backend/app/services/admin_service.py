"""
管理员服务层。
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import movie_crud, rating_crud, user_crud
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.user import User
from app.schemas.user import UserUpdate
from app.services.user_service import user_service


class AdminService:
    def _review_status(self, is_approved: Optional[bool]) -> str:
        return "approved" if bool(is_approved) else "rejected"

    async def get_overview_stats(self, db: AsyncSession) -> Dict[str, Any]:
        total_users = await user_crud.count_users(db)

        total_movies_result = await db.execute(select(func.count()).select_from(Movie))
        total_movies = total_movies_result.scalar() or 0

        total_ratings = await rating_crud.count(db, filters=[])

        thirty_days_ago_ts = int((datetime.utcnow() - timedelta(days=30)).timestamp())
        active_users_result = await db.execute(
            select(func.count(func.distinct(Rating.user_id))).where(Rating.timestamp >= thirty_days_ago_ts)
        )
        active_users_30d = active_users_result.scalar() or 0

        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        new_users_result = await db.execute(
            select(func.count()).select_from(User).where(User.create_time >= seven_days_ago)
        )
        new_users_7d = new_users_result.scalar() or 0

        daily_new_users = []
        for i in range(7):
            date = (datetime.utcnow() - timedelta(days=6 - i)).date()
            next_date = date + timedelta(days=1)
            count_result = await db.execute(
                select(func.count()).select_from(User).where(User.create_time >= date).where(User.create_time < next_date)
            )
            daily_new_users.append({"date": date.isoformat(), "count": count_result.scalar() or 0})

        hot_movies = await movie_crud.get_popular(db, limit=10)
        return {
            "total_users": total_users,
            "total_movies": total_movies,
            "total_ratings": total_ratings,
            "active_users_30d": active_users_30d,
            "new_users_7d": new_users_7d,
            "daily_new_users_7d": daily_new_users,
            "hot_movies": [
                {"id": m.id, "title_cn": m.title_cn, "title_en": m.title_en, "rating": m.rating}
                for m in hot_movies
            ],
        }

    async def get_users_admin(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        is_admin: Optional[bool] = None,
        is_active: Optional[bool] = None,
    ) -> Dict[str, Any]:
        stmt = select(User)
        if search:
            stmt = stmt.where(User.username.like(f"%{search}%"))
        if is_admin is not None:
            stmt = stmt.where(User.is_admin == is_admin)
        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(total_stmt)).scalar() or 0

        stmt = stmt.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)
        users = (await db.execute(stmt)).scalars().all()

        items = []
        for user in users:
            stats = await user_crud.get_user_stats(db, user_id=user.id)
            items.append(
                {
                    "id": user.id,
                    "username": user.username,
                    "avatar": user.avatar,
                    "create_time": user.create_time,
                    "is_admin": user.is_admin,
                    "is_active": user.is_active,
                    "ratings_count": stats["ratings_count"],
                    "watch_count": stats["watch_count"],
                    "favorite_count": stats["favorite_count"],
                    "browse_count": stats["browse_count"],
                }
            )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size if total > 0 else 0,
        }

    async def update_user_admin(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: UserUpdate,
        current_admin_id: int,
    ) -> User:
        if user_id == current_admin_id:
            if obj_in.is_active is False:
                raise ValueError("不能禁用当前登录管理员")
            if obj_in.is_admin is False:
                raise ValueError("不能取消当前登录管理员权限")
        return await user_service.update_user_status(db, user_id=user_id, obj_in=obj_in)

    async def delete_user_admin(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        current_admin_id: int,
    ) -> None:
        if user_id == current_admin_id:
            raise ValueError("不能删除当前登录管理员")

        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        try:
            await db.execute(text("DELETE FROM ratings WHERE user_id = :user_id"), {"user_id": user_id})
            await db.execute(text("DELETE FROM user_histories WHERE user_id = :user_id"), {"user_id": user_id})
            await db.execute(text("DELETE FROM recommendations WHERE user_id = :user_id"), {"user_id": user_id})
            await db.execute(text("DELETE FROM comment_likes WHERE user_id = :user_id"), {"user_id": user_id})
            await db.execute(text("DELETE FROM users WHERE id = :user_id"), {"user_id": user_id})
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise ValueError(f"删除用户失败: {str(e)}")

    async def get_ratings_admin(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        movie_name: Optional[str] = None,
        username: Optional[str] = None,
        review_status: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> Dict[str, Any]:
        stmt = select(Rating)
        if movie_name:
            stmt = stmt.join(Movie).where(or_(Movie.title_cn.like(f"%{movie_name}%"), Movie.title_en.like(f"%{movie_name}%")))
        if username:
            stmt = stmt.join(User).where(User.username.like(f"%{username}%"))
        if keyword:
            stmt = stmt.where(Rating.comment.like(f"%{keyword}%"))

        if review_status == "approved":
            stmt = stmt.where(Rating.is_approved.is_(True))
        elif review_status == "rejected":
            stmt = stmt.where(Rating.is_approved.is_(False))

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(total_stmt)).scalar() or 0

        stmt = stmt.order_by(Rating.id.desc()).offset((page - 1) * page_size).limit(page_size)
        ratings = (await db.execute(stmt)).scalars().all()

        items = []
        for rating in ratings:
            user = await user_crud.get(db, rating.user_id)
            movie = await movie_crud.get(db, rating.movie_id)
            created_at = datetime.fromtimestamp(rating.timestamp).isoformat() if rating.timestamp else None
            items.append(
                {
                    "id": rating.id,
                    "user_id": rating.user_id,
                    "username": user.username if user else "未知用户",
                    "movie_id": rating.movie_id,
                    "movie_title": movie.title_cn if movie else "未知电影",
                    "rating": rating.rating,
                    "comment": rating.comment or "",
                    "review_status": self._review_status(rating.is_approved),
                    "is_approved": bool(rating.is_approved),
                    "created_at": created_at,
                }
            )

        return {"items": items, "total": total, "page": page, "page_size": page_size}

    async def moderate_rating_admin(
        self,
        db: AsyncSession,
        *,
        rating_id: int,
        action: str,
    ) -> Dict[str, Any]:
        rating = await rating_crud.get(db, rating_id)
        if not rating:
            raise ValueError("评分不存在")

        action = action.lower()
        if action in ("approve", "pass"):
            rating.is_approved = True
        elif action in ("reject", "hide"):
            rating.is_approved = False
        else:
            raise ValueError("不支持的审核动作，仅支持 approve/reject")

        await db.commit()
        await db.refresh(rating)
        return {
            "id": rating.id,
            "review_status": self._review_status(rating.is_approved),
            "is_approved": bool(rating.is_approved),
            "comment": rating.comment or "",
        }

    async def moderate_ratings_batch_admin(
        self,
        db: AsyncSession,
        *,
        rating_ids: List[int],
        action: str,
    ) -> Dict[str, Any]:
        success = 0
        for rating_id in rating_ids:
            try:
                await self.moderate_rating_admin(db, rating_id=rating_id, action=action)
                success += 1
            except ValueError:
                continue
        return {"total": len(rating_ids), "success": success, "failed": len(rating_ids) - success}

    async def delete_rating_admin(self, db: AsyncSession, *, rating_id: int) -> None:
        rating = await rating_crud.get(db, rating_id)
        if not rating:
            raise ValueError("评分不存在")
        await rating_crud.delete(db, id=rating_id)


admin_service = AdminService()
