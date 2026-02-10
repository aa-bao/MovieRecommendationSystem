"""
认证服务层。

处理用户认证相关的业务逻辑。
"""
from typing import Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import user_crud
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.core.security import get_password_hash, verify_password
from app.core.auth import create_access_token


class AuthService:
    """认证业务逻辑服务。"""

    async def register(
        self,
        db: AsyncSession,
        *,
        obj_in: UserCreate
    ) -> Dict[str, Any]:
        """
        用户注册。

        业务规则：
        1. 检查用户名是否已存在
        2. 哈希密码
        3. 创建用户
        4. 生成访问令牌

        Args:
            db: 数据库会话
            obj_in: 注册数据

        Returns:
            包含令牌和用户信息的字典

        Raises:
            ValueError: 用户名已存在时
        """
        # 检查用户名是否存在
        if await user_crud.username_exists(db, username=obj_in.username):
            raise ValueError("用户名已存在")

        # 哈希密码
        hashed_password = get_password_hash(obj_in.password)

        # 创建用户
        user = await user_crud.create_user(
            db, obj_in=obj_in, hashed_password=hashed_password
        )

        # 生成访问令牌
        access_token = create_access_token(data={"sub": str(user.id)})

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user
        }

    async def login(
        self,
        db: AsyncSession,
        *,
        obj_in: UserLogin
    ) -> Dict[str, Any]:
        """
        用户登录。

        业务规则：
        1. 查找用户
        2. 验证密码
        3. 检查账号状态
        4. 生成访问令牌

        Args:
            db: 数据库会话
            obj_in: 登录数据

        Returns:
            包含令牌和用户信息的字典

        Raises:
            ValueError: 用户名或密码错误时
        """
        # 查找用户（去除首尾空格）
        username = obj_in.username.strip()
        user = await user_crud.get_by_username(db, username=username)

        if not user:
            raise ValueError("用户名或密码错误")

        # 验证密码
        if not verify_password(obj_in.password, user.password):
            raise ValueError("用户名或密码错误")

        # 检查账号是否激活
        if not user.is_active:
            raise ValueError("账号已被禁用")

        # 生成访问令牌
        access_token = create_access_token(data={"sub": str(user.id)})

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user
        }

    async def verify_token_and_get_user(
        self,
        db: AsyncSession,
        *,
        user_id: int
    ) -> User:
        """
        验证令牌并获取用户信息。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            用户对象

        Raises:
            ValueError: 用户不存在或账号被禁用时
        """
        user = await user_crud.get(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        if not user.is_active:
            raise ValueError("账号已被禁用")

        return user


# 单例实例
auth_service = AuthService()
