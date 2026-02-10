"""
用户服务层。

处理用户相关的业务逻辑，协调 CRUD 操作。
"""
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import user_crud
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserProfileUpdate
from app.core.security import get_password_hash, verify_password


class UserService:
    """用户业务逻辑服务。"""

    async def create_user(
        self,
        db: AsyncSession,
        *,
        obj_in: UserCreate
    ) -> User:
        """
        创建新用户。

        业务规则：
        1. 检查用户名是否已存在
        2. 对密码进行哈希处理
        3. 创建用户

        Args:
            db: 数据库会话
            obj_in: 创建数据

        Returns:
            创建的用户对象

        Raises:
            ValueError: 用户名已存在时
        """
        # 检查用户名是否存在
        if await user_crud.username_exists(db, username=obj_in.username):
            raise ValueError("用户名已存在")

        # 哈希密码
        hashed_password = get_password_hash(obj_in.password)

        # 创建用户
        return await user_crud.create_user(
            db, obj_in=obj_in, hashed_password=hashed_password
        )

    async def authenticate_user(
        self,
        db: AsyncSession,
        *,
        username: str,
        password: str
    ) -> Optional[User]:
        """
        验证用户凭据。

        Args:
            db: 数据库会话
            username: 用户名
            password: 明文密码

        Returns:
            验证成功返回用户对象，否则返回 None
        """
        user = await user_crud.get_by_username(db, username=username)
        if not user:
            return None
        if not verify_password(password, user.password):
            return None
        if not user.is_active:
            return None
        return user

    async def update_profile(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: UserProfileUpdate
    ) -> User:
        """
        更新用户资料。

        业务规则：
        1. 如果修改用户名，检查新用户名是否已存在
        2. 更新用户信息

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 更新数据

        Returns:
            更新后的用户对象

        Raises:
            ValueError: 用户不存在或用户名已存在时
        """
        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        # 如果要修改用户名，检查是否已存在
        if obj_in.username and obj_in.username != user.username:
            if await user_crud.username_exists(
                db, username=obj_in.username, exclude_user_id=user_id
            ):
                raise ValueError("用户名已存在")

        # 更新资料
        update_data = obj_in.model_dump(exclude_unset=True)
        return await user_crud.update(db, db_obj=user, obj_in=update_data)

    async def update_password(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        old_password: str,
        new_password: str
    ) -> User:
        """
        更新用户密码。

        业务规则：
        1. 验证旧密码是否正确
        2. 更新为新密码

        Args:
            db: 数据库会话
            user_id: 用户 ID
            old_password: 旧密码
            new_password: 新密码

        Returns:
            更新后的用户对象

        Raises:
            ValueError: 用户不存在或旧密码错误时
        """
        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        # 验证旧密码
        if not verify_password(old_password, user.password):
            raise ValueError("旧密码错误")

        # 哈希新密码并更新
        hashed_password = get_password_hash(new_password)
        return await user_crud.update_password(
            db, user_id=user_id, hashed_password=hashed_password
        )

    async def update_avatar(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        avatar_url: str
    ) -> User:
        """
        更新用户头像。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            avatar_url: 头像 URL

        Returns:
            更新后的用户对象

        Raises:
            ValueError: 用户不存在时
        """
        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        return await user_crud.update_avatar(
            db, user_id=user_id, avatar_url=avatar_url
        )

    async def get_users_paginated(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        active_only: bool = False
    ) -> Dict[str, Any]:
        """
        获取用户列表（分页），包含统计信息。

        Args:
            db: 数据库会话
            page: 页码（从1开始）
            page_size: 每页数量
            active_only: 是否只返回激活用户

        Returns:
            包含用户列表和分页信息的字典
        """
        skip = (page - 1) * page_size
        total = await user_crud.count_users(db, active_only=active_only)
        users = await user_crud.get_users_with_stats(
            db, skip=skip, limit=page_size, active_only=active_only
        )

        return {
            "items": users,
            "total": total,
            "page": page,
            "page_size": page_size
        }

    async def update_user_status(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: UserUpdate
    ) -> User:
        """
        更新用户状态（管理员功能）。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            obj_in: 更新数据

        Returns:
            更新后的用户对象

        Raises:
            ValueError: 用户不存在时
        """
        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        update_data = obj_in.model_dump(exclude_unset=True)
        return await user_crud.update(db, db_obj=user, obj_in=update_data)

    async def delete_user(
        self,
        db: AsyncSession,
        *,
        user_id: int
    ) -> None:
        """
        删除用户（管理员功能）。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Raises:
            ValueError: 用户不存在时
        """
        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        await user_crud.delete(db, id=user_id)


# 单例实例
user_service = UserService()
