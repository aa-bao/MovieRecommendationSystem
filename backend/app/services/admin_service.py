"""
管理员服务层。

处理管理员相关的业务逻辑和统计功能。
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy import select, func, delete, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.crud import user_crud, movie_crud, rating_crud
from app.models.user import User
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.user_history import UserHistory
from app.schemas.user import UserCreate, UserUpdate, AdminUserCreate


class AdminService:
    """管理员业务逻辑服务。"""

    async def get_overview_stats(
        self,
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        获取管理员概览统计数据。

        Args:
            db: 数据库会话

        Returns:
            包含统计数据的字典
        """
        # 总用户数
        total_users = await user_crud.count_users(db)

        # 总电影数
        stmt = select(func.count()).select_from(Movie)
        result = await db.execute(stmt)
        total_movies = result.scalar()

        # 总评论数
        total_ratings = await rating_crud.count(db, filters=[])

        # 近30天活跃用户数
        thirty_days_ago_timestamp = int((datetime.utcnow() - timedelta(days=30)).timestamp())
        active_users_result = await db.execute(
            select(func.count(func.distinct(Rating.user_id)))
            .where(Rating.timestamp >= thirty_days_ago_timestamp)
        )
        active_users_30d = active_users_result.scalar()

        # 近7天新注册用户
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        new_users_7d_result = await db.execute(
            select(func.count()).select_from(User)
            .where(User.create_time >= seven_days_ago)
        )
        new_users_7d = new_users_7d_result.scalar()

        # 近7天每日新注册用户趋势
        daily_new_users = []
        for i in range(7):
            date = (datetime.utcnow() - timedelta(days=6-i)).date()
            next_date = date + timedelta(days=1)

            count_result = await db.execute(
                select(func.count()).select_from(User)
                .where(User.create_time >= date)
                .where(User.create_time < next_date)
            )
            count = count_result.scalar()

            daily_new_users.append({
                "date": date.isoformat(),
                "count": count
            })

        # 热门电影 TOP 10
        hot_movies = await movie_crud.get_popular(db, limit=10)

        return {
            "total_users": total_users,
            "total_movies": total_movies,
            "total_ratings": total_ratings,
            "active_users_30d": active_users_30d,
            "new_users_7d": new_users_7d,
            "daily_new_users_7d": daily_new_users,
            "hot_movies": [
                {
                    "id": m.id,
                    "title_cn": m.title_cn,
                    "title_en": m.title_en,
                    "rating": m.rating
                }
                for m in hot_movies
            ]
        }

    async def get_users_admin(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        is_admin: Optional[bool] = None,
        is_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        管理员获取用户列表。

        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页数量
            search: 搜索关键词
            is_admin: 筛选管理员
            is_active: 筛选激活状态

        Returns:
            包含用户列表和分页信息的字典
        """
        # 构建查询
        stmt = select(User)

        if search:
            stmt = stmt.where(User.username.like(f"%{search}%"))
        if is_admin is not None:
            stmt = stmt.where(User.is_admin == is_admin)
        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)

        # 获取总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total = total_result.scalar()

        # 分页
        skip = (page - 1) * page_size
        stmt = stmt.offset(skip).limit(page_size).order_by(User.id.desc())

        # 执行查询
        result = await db.execute(stmt)
        users = result.scalars().all()

        # 为每个用户加载统计信息
        items = []
        for user in users:
            stats = await user_crud.get_user_stats(db, user_id=user.id)
            items.append({
                "id": user.id,
                "username": user.username,
                "avatar": user.avatar,
                "create_time": user.create_time,
                "is_admin": user.is_admin,
                "is_active": user.is_active,
                "ratings_count": stats["ratings_count"],
                "watch_count": stats["watch_count"],
                "favorite_count": stats["favorite_count"],
                "browse_count": stats["browse_count"]
            })

        total_pages = (total + page_size - 1) // page_size if total > 0 else 0

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }

    async def update_user_admin(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: UserUpdate,
        current_admin_id: int
    ) -> User:
        """
        管理员更新用户信息。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 更新数据
            current_admin_id: 当前管理员 ID

        Returns:
            更新后的用户对象

        Raises:
            ValueError: 用户不存在或试图修改自己时
        """
        if user_id == current_admin_id:
            raise ValueError("不能修改自己的状态")

        return await user_service.update_user_status(
            db, user_id=user_id, obj_in=obj_in
        )

    async def delete_user_admin(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        current_admin_id: int
    ) -> None:
        """
        管理员删除用户。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            current_admin_id: 当前管理员 ID

        Raises:
            ValueError: 用户不存在或试图删除自己时
        """
        if user_id == current_admin_id:
            raise ValueError("不能删除自己")

        # 检查用户是否存在
        user_stmt = select(User).where(User.id == user_id)
        user_result = await db.execute(user_stmt)
        user = user_result.scalar_one_or_none()
        if not user:
            raise ValueError("用户不存在")

        try:
            # 删除评分记录
            await db.execute(
                text("DELETE FROM ratings WHERE user_id = :user_id"),
                {"user_id": user_id}
            )

            # 删除用户行为记录
            try:
                await db.execute(
                    text("DELETE FROM user_histories WHERE user_id = :user_id"),
                    {"user_id": user_id}
                )
            except Exception:
                pass  # 表可能不存在

            # 删除推荐记录
            try:
                await db.execute(
                    text("DELETE FROM recommendations WHERE user_id = :user_id"),
                    {"user_id": user_id}
                )
            except Exception:
                pass  # 表可能不存在

            # 删除评论点赞记录
            try:
                await db.execute(
                    text("DELETE FROM comment_likes WHERE user_id = :user_id"),
                    {"user_id": user_id}
                )
            except Exception:
                pass  # 表可能不存在

            # 删除用户
            await db.execute(
                text("DELETE FROM users WHERE id = :user_id"),
                {"user_id": user_id}
            )

            # 提交事务
            await db.commit()
            
        except Exception as e:
            # 回滚事务
            await db.rollback()
            raise ValueError(f"删除用户失败: {str(e)}")

    async def get_ratings_admin(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        movie_name: Optional[str] = None,
        username: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        管理员获取评分列表。

        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页数量
            movie_name: 搜索电影名称
            username: 搜索用户名

        Returns:
            包含评分列表和分页信息的字典
        """
        stmt = select(Rating)

        # 筛选条件
        if movie_name:
            stmt = stmt.join(Movie).where(
                or_(
                    Movie.title_cn.like(f"%{movie_name}%"),
                    Movie.title_en.like(f"%{movie_name}%")
                )
            )
        if username:
            stmt = stmt.join(User).where(User.username.like(f"%{username}%"))

        # 获取总数（简化处理）
        result = await db.execute(stmt.limit(page_size))
        ratings = result.scalars().all()
        total = len(ratings)

        # 构建响应
        items = []
        for rating in ratings:
            # 获取用户名
            user_stmt = select(User).where(User.id == rating.user_id)
            user_result = await db.execute(user_stmt)
            user = user_result.scalar_one_or_none()

            # 获取电影标题
            movie_stmt = select(Movie).where(Movie.id == rating.movie_id)
            movie_result = await db.execute(movie_stmt)
            movie = movie_result.scalar_one_or_none()

            # 转换时间戳
            created_at = None
            if rating.timestamp:
                created_at = datetime.fromtimestamp(rating.timestamp).isoformat()

            items.append({
                "id": rating.id,
                "user_id": rating.user_id,
                "username": user.username if user else "未知用户",
                "movie_id": rating.movie_id,
                "movie_title": movie.title_cn if movie else "未知电影",
                "rating": rating.rating,
                "comment": rating.comment,
                "created_at": created_at
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def delete_rating_admin(
        self,
        db: AsyncSession,
        *,
        rating_id: int
    ) -> None:
        """
        管理员删除评分。

        Args:
            db: 数据库会话
            rating_id: 评分 ID

        Raises:
            ValueError: 评分不存在时
        """
        rating = await rating_crud.get(db, rating_id)
        if not rating:
            raise ValueError("评分不存在")

        await rating_crud.delete(db, id=rating_id)


# 导入 user_service（避免循环导入）
from app.services.user_service import user_service

# 单例实例
admin_service = AdminService()
