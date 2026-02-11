"""
用户行为服务层。

处理用户行为记录、查询和统计的业务逻辑。
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy import select, desc, func, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.user_history import UserHistory, BehaviorType
from app.models.movie import Movie
from app.schemas.user_history import UserHistoryCreate


class UserBehaviorService:
    """用户行为业务逻辑服务。"""

    async def get_interaction_status(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        movie_id: int
    ) -> Dict[str, bool]:
        """
        获取用户对电影的交互状态。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            movie_id: 电影 ID

        Returns:
            包含收藏和观看状态的字典
        """
        # 检查是否收藏
        collect_stmt = select(UserHistory).where(
            and_(
                UserHistory.user_id == user_id,
                UserHistory.movie_id == movie_id,
                UserHistory.behavior_type == BehaviorType.COLLECT
            )
        )
        collect_result = await db.execute(collect_stmt)
        is_collected = collect_result.scalar_one_or_none() is not None

        # 检查是否已看
        watch_stmt = select(UserHistory).where(
            and_(
                UserHistory.user_id == user_id,
                UserHistory.movie_id == movie_id,
                UserHistory.behavior_type == BehaviorType.WATCH
            )
        )
        watch_result = await db.execute(watch_stmt)
        is_watched = watch_result.scalar_one_or_none() is not None

        return {
            "is_collected": is_collected,
            "is_watched": is_watched
        }

    async def record_behavior(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: UserHistoryCreate
    ) -> UserHistory:
        """
        记录用户行为。

        业务规则：
        1. 验证电影存在
        2. 对 browse/click 行为，1分钟内去重
        3. 对 watch/collect 行为，完全去重

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 行为数据

        Returns:
            创建或已有的行为记录

        Raises:
            ValueError: 电影不存在时
        """
        # 验证电影存在
        movie_stmt = select(Movie).where(Movie.id == obj_in.movie_id)
        movie_result = await db.execute(movie_stmt)
        if not movie_result.scalar_one_or_none():
            raise ValueError("电影不存在")

        # browse/click - 1分钟内去重
        if obj_in.behavior_type in [BehaviorType.BROWSE, BehaviorType.CLICK]:
            one_minute_ago = datetime.utcnow() - timedelta(minutes=1)
            check_stmt = select(UserHistory).options(
                selectinload(UserHistory.movie).selectinload(Movie.categories)
            ).where(
                and_(
                    UserHistory.user_id == user_id,
                    UserHistory.movie_id == obj_in.movie_id,
                    UserHistory.behavior_type == obj_in.behavior_type,
                    UserHistory.create_time > one_minute_ago
                )
            )
            result = await db.execute(check_stmt)
            existing = result.scalar_one_or_none()
            if existing:
                return existing

        # watch/collect - 完全去重
        if obj_in.behavior_type in [BehaviorType.WATCH, BehaviorType.COLLECT]:
            check_stmt = select(UserHistory).options(
                selectinload(UserHistory.movie).selectinload(Movie.categories)
            ).where(
                and_(
                    UserHistory.user_id == user_id,
                    UserHistory.movie_id == obj_in.movie_id,
                    UserHistory.behavior_type == obj_in.behavior_type
                )
            )
            result = await db.execute(check_stmt)
            existing = result.scalar_one_or_none()
            if existing:
                return existing

        # 创建新记录
        db_obj = UserHistory(
            user_id=user_id,
            movie_id=obj_in.movie_id,
            behavior_type=obj_in.behavior_type
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        # 重新查询以确保加载 movie 及其 categories 关系
        # 这是为了避免在 Pydantic 序列化时出现 MissingGreenlet 错误
        stmt = select(UserHistory).options(
            selectinload(UserHistory.movie).selectinload(Movie.categories)
        ).where(UserHistory.id == db_obj.id)
        
        result = await db.execute(stmt)
        return result.scalar_one()

    async def delete_behavior(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        movie_id: int,
        behavior_type: str
    ) -> None:
        """
        删除用户行为。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            movie_id: 电影 ID
            behavior_type: 行为类型（字符串）

        Raises:
            ValueError: 行为记录不存在时
        """
        # 将字符串转换为枚举
        try:
            behavior_enum = BehaviorType(behavior_type.lower())
        except ValueError:
            raise ValueError("无效的行为类型")

        stmt = select(UserHistory).where(
            and_(
                UserHistory.user_id == user_id,
                UserHistory.movie_id == movie_id,
                UserHistory.behavior_type == behavior_enum
            )
        )
        result = await db.execute(stmt)
        behavior = result.scalar_one_or_none()

        if not behavior:
            raise ValueError("行为记录不存在")

        await db.delete(behavior)
        await db.commit()

    async def get_behaviors_paginated(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        behavior_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        获取用户行为历史（分页）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            behavior_type: 行为类型筛选
            page: 页码
            page_size: 每页数量

        Returns:
            包含行为列表和分页信息的字典
        """
        # 计算总数
        count_stmt = select(func.count()).where(UserHistory.user_id == user_id)
        if behavior_type:
            count_stmt = count_stmt.where(UserHistory.behavior_type == behavior_type)
        total_result = await db.execute(count_stmt)
        total = total_result.scalar_one()

        # 分页查询
        skip = (page - 1) * page_size
        stmt = select(UserHistory).options(
            selectinload(UserHistory.movie).selectinload(Movie.categories)
        ).where(UserHistory.user_id == user_id)

        if behavior_type:
            stmt = stmt.where(UserHistory.behavior_type == behavior_type)

        stmt = stmt.order_by(desc(UserHistory.create_time)).offset(skip).limit(page_size)

        result = await db.execute(stmt)
        behaviors = result.scalars().all()

        # 构建响应
        items = []
        for b in behaviors:
            movie_data = None
            if b.movie:
                categories = [c.name for c in b.movie.categories] if b.movie.categories else []
                movie_data = {
                    "id": b.movie.id,
                    "title_cn": b.movie.title_cn,
                    "title_en": b.movie.title_en,
                    "poster_image": b.movie.poster_image,
                    "banner_image": b.movie.banner_image,
                    "director": b.movie.director,
                    "writer": b.movie.writer,
                    "actors": b.movie.actors,
                    "country": b.movie.country,
                    "language": b.movie.language,
                    "duration": b.movie.duration,
                    "description": b.movie.description,
                    "release_year": b.movie.release_year,
                    "avg_rating": b.movie.avg_rating,
                    "categories": categories
                }

            items.append({
                "id": b.id,
                "user_id": b.user_id,
                "movie_id": b.movie_id,
                "behavior_type": b.behavior_type,
                "create_time": b.create_time,
                "movie": movie_data
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def get_behavior_stats(
        self,
        db: AsyncSession,
        *,
        user_id: int
    ) -> Dict[str, Any]:
        """
        获取用户行为统计。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            包含各类行为统计的字典
        """
        stmt = select(
            UserHistory.behavior_type,
            func.count(UserHistory.id)
        ).where(
            UserHistory.user_id == user_id
        ).group_by(UserHistory.behavior_type)

        result = await db.execute(stmt)
        stats = {}
        for row in result.all():
            behavior_type = row[0]
            key = behavior_type.value if hasattr(behavior_type, 'value') else str(behavior_type)
            stats[key] = row[1]

        return {
            "user_id": user_id,
            "total_clicks": stats.get("click", 0),
            "total_browses": stats.get("browse", 0),
            "total_watches": stats.get("watch", 0),
            "total_collects": stats.get("collect", 0),
            "total": sum(stats.values())
        }


# 单例实例
user_behavior_service = UserBehaviorService()
