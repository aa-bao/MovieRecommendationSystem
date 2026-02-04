"""
推荐 API 路由。
处理个性化推荐。
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_current_user_optional
from app.schemas.recommendation import RecommendationResponse
from app.core.recommendation import recommendation_engine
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

    - **n**: 推荐数量（1-50）
    - 返回基于用户历史观看的推荐，或热门电影（冷启动用户）
    - 已认证用户：获取个性化推荐
    - 未认证用户：获取热门电影推荐
    """
    if current_user is None:
        # 未认证用户返回热门电影
        recommendations = await recommendation_engine.get_popular_movies(db, n)
    else:
        # 已认证用户获取个性化推荐
        recommendations = await recommendation_engine.get_recommendations(
            db, current_user.id, n
        )

    return recommendations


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
    recommendations = await recommendation_engine.get_popular_movies(db, n)
    return recommendations
