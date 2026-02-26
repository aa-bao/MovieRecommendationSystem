"""
用户 CRUD 操作。
"""
from typing import List, Optional
from sqlalchemy import select, or_, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.user import User
from app.models.rating import Rating
from app.models.user_history import UserHistory
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    """用户的 CRUD 操作。"""

    async def get_by_username(
        self,
        db: AsyncSession,
        *,
        username: str
    ) -> Optional[User]:
        """
        根据用户名获取用户。

        Args:
            db: 数据库会话
            username: 用户名

        Returns:
            用户对象或 None
        """
        stmt = select(User).where(User.username == username)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username_or_none(
        self,
        db: AsyncSession,
        *,
        username: str
    ) -> Optional[User]:
        """
        根据用户名获取用户（不存在不报错）。

        Args:
            db: 数据库会话
            username: 用户名

        Returns:
            用户对象或 None
        """
        return await self.get_by_username(db, username=username)

    async def create_user(
        self,
        db: AsyncSession,
        *,
        obj_in: UserCreate,
        hashed_password: str
    ) -> User:
        """
        创建新用户。

        Args:
            db: 数据库会话
            obj_in: 创建数据
            hashed_password: 哈希后的密码

        Returns:
            创建的用户对象
        """
        db_obj = User(
            username=obj_in.username,
            password=hashed_password,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update_password(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        hashed_password: str
    ) -> Optional[User]:
        """
        更新用户密码。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            hashed_password: 新的哈希密码

        Returns:
            更新后的用户对象或 None
        """
        user = await self.get(db, user_id)
        if user:
            user.password = hashed_password
            await db.commit()
            await db.refresh(user)
        return user

    async def update_avatar(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        avatar_url: str
    ) -> Optional[User]:
        """
        更新用户头像。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            avatar_url: 头像 URL

        Returns:
            更新后的用户对象或 None
        """
        user = await self.get(db, user_id)
        if user:
            user.avatar = avatar_url
            await db.commit()
            await db.refresh(user)
        return user

    async def search_users(
        self,
        db: AsyncSession,
        *,
        keyword: str,
        skip: int = 0,
        limit: int = 20
    ) -> List[User]:
        """
        搜索用户（按用户名）。

        Args:
            db: 数据库会话
            keyword: 搜索关键词
            skip: 跳过的记录数
            limit: 返回的记录数限制

        Returns:
            用户列表
        """
        stmt = select(User).where(
            User.username.ilike(f"%{keyword}%")
        ).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def count_users(
        self,
        db: AsyncSession,
        *,
        active_only: bool = False
    ) -> int:
        """
        统计用户数量。

        Args:
            db: 数据库会话
            active_only: 是否只统计激活用户

        Returns:
            用户总数
        """
        stmt = select(func.count()).select_from(User)
        if active_only:
            stmt = stmt.where(User.is_active == True)
        result = await db.execute(stmt)
        return result.scalar()

    async def get_user_stats(
        self,
        db: AsyncSession,
        *,
        user_id: int
    ) -> dict:
        """
        获取用户统计信息。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            包含评分数量、观看数、收藏数、浏览数和行为记录数量的字典
        """
        from app.models.user_history import BehaviorType

        # 统计评分数量
        rating_stmt = select(func.count()).where(Rating.user_id == user_id)
        rating_result = await db.execute(rating_stmt)
        ratings_count = rating_result.scalar() or 0

        # 统计观看数量 (watch 行为)
        watch_stmt = select(func.count()).where(
            UserHistory.user_id == user_id,
            UserHistory.behavior_type == BehaviorType.WATCH
        )
        watch_result = await db.execute(watch_stmt)
        watch_count = watch_result.scalar() or 0

        # 统计收藏数量 (favorite 行为)
        favorite_stmt = select(func.count()).where(
            UserHistory.user_id == user_id,
            UserHistory.behavior_type == BehaviorType.FAVORITE
        )
        favorite_result = await db.execute(favorite_stmt)
        favorite_count = favorite_result.scalar() or 0

        # 统计浏览数量 (browse 行为)
        browse_stmt = select(func.count()).where(
            UserHistory.user_id == user_id,
            UserHistory.behavior_type == BehaviorType.BROWSE
        )
        browse_result = await db.execute(browse_stmt)
        browse_count = browse_result.scalar() or 0

        # 统计行为记录总数
        behavior_stmt = select(func.count()).where(UserHistory.user_id == user_id)
        behavior_result = await db.execute(behavior_stmt)
        behaviors_count = behavior_result.scalar() or 0

        return {
            "ratings_count": ratings_count,
            "watch_count": watch_count,
            "favorite_count": favorite_count,
            "browse_count": browse_count,
            "behaviors_count": behaviors_count,
        }

    async def get_users_with_stats(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 20,
        active_only: bool = False
    ) -> List[dict]:
        """
        获取用户列表及其统计信息。

        Args:
            db: 数据库会话
            skip: 跳过的记录数
            limit: 返回的记录数限制
            active_only: 是否只返回激活用户

        Returns:
            包含用户和统计信息的字典列表
        """
        stmt = select(User)
        if active_only:
            stmt = stmt.where(User.is_active == True)
        stmt = stmt.offset(skip).limit(limit)
        result = await db.execute(stmt)
        users = result.scalars().all()

        users_with_stats = []
        for user in users:
            stats = await self.get_user_stats(db, user_id=user.id)
            users_with_stats.append({
                "id": user.id,
                "username": user.username,
                "avatar": user.avatar,
                "create_time": user.create_time,
                "is_admin": user.is_admin,
                "is_active": user.is_active,
                "ratings_count": stats["ratings_count"],
                "behaviors_count": stats["behaviors_count"],
            })

        return users_with_stats

    async def authenticate(
        self,
        db: AsyncSession,
        *,
        username: str,
        hashed_password: str
    ) -> Optional[User]:
        """
        验证用户凭据。

        Args:
            db: 数据库会话
            username: 用户名
            hashed_password: 哈希后的密码

        Returns:
            验证成功返回用户对象，否则返回 None
        """
        stmt = select(User).where(
            and_(
                User.username == username,
                User.password == hashed_password,
                User.is_active == True
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def username_exists(
        self,
        db: AsyncSession,
        *,
        username: str,
        exclude_user_id: Optional[int] = None
    ) -> bool:
        """
        检查用户名是否已存在。

        Args:
            db: 数据库会话
            username: 用户名
            exclude_user_id: 排除的用户 ID（用于更新时检查）

        Returns:
            用户名是否存在
        """
        stmt = select(User).where(User.username == username)
        if exclude_user_id:
            stmt = stmt.where(User.id != exclude_user_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none() is not None


# 单例实例
user_crud = CRUDUser(User)
