"""
认证 API 路由。
处理用户注册、登录和认证。
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.dependencies import get_db, get_current_user
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.core.auth import hash_password, verify_password, create_access_token
from app.models.user import User

from sqlalchemy import select


router = APIRouter()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    用户注册。

    - **username**: 用户名（3-50字符）
    - **password**: 密码（至少6字符）

    返回 JWT 访问令牌和用户信息。
    """
    # 检查用户名是否已存在
    stmt = select(User).where(User.username == user_data.username)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 创建新用户
    new_user = User(
        username=user_data.username,
        password=hash_password(user_data.password)
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # 生成访问令牌
    access_token = create_access_token(data={"sub": str(new_user.id)})

    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(new_user)
    )


@router.post("/login", response_model=Token)
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    用户登录。

    - **username**: 用户名
    - **password**: 密码

    返回 JWT 访问令牌和用户信息。
    """
    # 查找用户
    # 确保用户名不包含首尾空格
    username = login_data.username.strip()
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 验证密码
    if not verify_password(login_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 生成访问令牌
    access_token = create_access_token(data={"sub": str(user.id)})

    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_db)):
    """
    获取当前认证用户信息。

    需要在请求头中提供有效的 JWT 令牌：
    - **Authorization**: Bearer <token>
    """
    # 这个端点需要认证，实际使用时应该用 get_current_user 依赖
    # 这里为了演示简单处理
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="请使用 /api/auth/verify-token 端点"
    )


@router.post("/verify-token")
async def verify_token_endpoint(
    user: User = Depends(get_current_user)
):
    """
    验证 JWT 令牌并返回用户信息。

    需要在请求头中提供：
    - **Authorization**: Bearer <token>
    """
    return {"user": UserResponse.model_validate(user)}
