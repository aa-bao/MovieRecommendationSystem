"""
FastAPI 依赖注入。

整合所有常用的依赖项，供 API 路由使用。
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.models.user import User
from app.core.auth import verify_token


# 数据库会话依赖
async def get_db() -> AsyncSession:
    """
    获取数据库会话。

    Yields:
        AsyncSession: 数据库会话
    """
    async with async_session_factory() as session:
        yield session


# OAuth2 密码模式
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    获取当前认证用户。

    Args:
        token: JWT 令牌
        db: 数据库会话

    Returns:
        User: 当前用户对象

    Raises:
        HTTPException: 认证失败时
    """
    from app.crud import user_crud

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # 验证令牌
    payload = verify_token(token)
    if payload is None:
        raise credentials_exception

    # 获取用户 ID
    user_id: int = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    # 查询用户
    user = await user_crud.get(db, id=user_id)
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户账号已被禁用"
        )

    return user


async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    获取当前用户（可选认证）。

    如果提供了令牌则验证并返回用户，否则返回 None。

    Args:
        token: JWT 令牌（可选）
        db: 数据库会话

    Returns:
        User | None: 用户对象或 None
    """
    if token is None:
        return None

    try:
        return await get_current_user(token, db)
    except HTTPException:
        return None


async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    获取当前管理员用户。

    Args:
        current_user: 当前用户

    Returns:
        User: 管理员用户对象

    Raises:
        HTTPException: 用户不是管理员时
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


# 保留旧名称的别名以保持向后兼容
get_db = get_db
get_current_user = get_current_user
get_current_user_optional = get_current_user_optional
get_current_admin = get_current_admin


__all__ = [
    "get_db",
    "get_current_user",
    "get_current_user_optional",
    "get_current_admin",
    "oauth2_scheme",
]
