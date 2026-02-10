"""
认证 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.services.auth_service import auth_service
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.models.user import User


router = APIRouter()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    用户注册。

    - **username**: 用户名（3-50字符）
    - **password**: 密码（至少6字符）

    返回 JWT 访问令牌和用户信息。
    """
    try:
        result = await auth_service.register(db, obj_in=user_data)
        return Token(
            access_token=result["access_token"],
            token_type=result["token_type"],
            user=UserResponse.model_validate(result["user"])
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    用户登录。

    - **username**: 用户名
    - **password**: 密码

    返回 JWT 访问令牌和用户信息。
    """
    try:
        result = await auth_service.login(db, obj_in=login_data)
        return Token(
            access_token=result["access_token"],
            token_type=result["token_type"],
            user=UserResponse.model_validate(result["user"])
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/verify-token")
async def verify_token_endpoint(
    current_user: User = Depends(get_current_user)
):
    """
    验证 JWT 令牌并返回用户信息。

    需要在请求头中提供：
    - **Authorization**: Bearer <token>
    """
    return {
        "user": UserResponse.model_validate(current_user)
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    获取当前认证用户信息。

    需要在请求头中提供有效的 JWT 令牌：
    - **Authorization**: Bearer <token>
    """
    return UserResponse.model_validate(current_user)
