"""
推荐 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
优先从缓存表读取，回退到实时预测。
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user_optional
from app.services.recommendation_service import recommendation_service
from app.schemas.recommendation import RecommendationResponse
from app.models.user import User


router = APIRouter()


@router.get("/", response_model=list[RecommendationResponse])
async def get_recommendations(
    n: int = Query(10, ge=1, le=50, description="推荐数量"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取个性化推荐。

    优先级：
    1. 从 daily_recommendations 缓存表读取
    2. 缓存不存在时回退到实时预测
    3. 未认证用户返回热门电影
    """
    return await recommendation_service.get_recommendations(
        db, user=current_user, n=n
    )


@router.get("/popular", response_model=list[RecommendationResponse])
async def get_popular(
    n: int = Query(10, ge=1, le=50, description="返回数量"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取热门电影推荐。

    - **n**: 返回数量（1-50）
    - 基于全局评分的热门电影
    """
    return await recommendation_service.get_popular_movies(db, n=n)


@router.get("/cache/status")
async def get_cache_status(
    db: AsyncSession = Depends(get_db)
):
    """
    获取推荐缓存状态（管理员用）。

    返回最新的缓存日期、模型版本等信息
    """
    return await recommendation_service.get_cache_status(db)
