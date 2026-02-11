"""
用户偏好分析 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.services.user_preference_service import user_preference_service
from app.models.user import User


router = APIRouter()


@router.get("/history")
async def get_user_history_analysis(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户的历史行为分析。

    返回用户的评分统计、行为统计、最近活动等。
    """
    return await user_preference_service.analyze_user_history(
        db, user_id=current_user.id
    )


@router.get("/favorite-genres")
async def get_favorite_genres(
    top_n: int = 5,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户偏好的电影类型。

    - **top_n**: 返回前 N 个偏好类型（默认5）
    """
    return await user_preference_service.get_favorite_genres(
        db, user_id=current_user.id, top_n=top_n
    )


@router.get("/favorite-actors")
async def get_favorite_actors(
    top_n: int = 5,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户偏好的演员。

    - **top_n**: 返回前 N 个偏好演员（默认5）
    """
    return await user_preference_service.get_favorite_actors(
        db, user_id=current_user.id, top_n=top_n
    )


@router.get("/profile")
async def get_preference_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户的完整偏好画像。

    综合返回用户类型、活跃度、偏好的类型和演员等。
    """
    return await user_preference_service.get_preference_profile(
        db, user_id=current_user.id
    )
