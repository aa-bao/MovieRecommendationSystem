"""
推荐 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user_optional
from app.services.recommendation_service import recommendation_service
from app.schemas.recommendation import RecommendationResponse
from app.models.user import User
from app.config import settings
import os


router = APIRouter()


@router.get("/", response_model=list[RecommendationResponse])
async def get_recommendations(
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取个性化推荐。

    每个用户每天固定推荐10部电影，不允许重新推荐。

    优先级：
    1. 已认证用户：从数据库读取预计算的推荐
    2. 未认证用户：返回热门电影
    """
    return await recommendation_service.get_recommendations(
        db, user=current_user, n=10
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
async def get_cache_status(db: AsyncSession = Depends(get_db)):
    """
    获取推荐缓存状态。

    返回推荐表中的数据统计信息。
    """
    from app.models.recommendation import Recommendation
    from sqlalchemy import func, select
    from datetime import datetime

    # 查询推荐表统计信息
    total_count = await db.execute(select(func.count(Recommendation.id)))
    total_records = total_count.scalar()

    # 查询今日推荐数量
    today = datetime.now().date()
    today_count = await db.execute(
        select(func.count(Recommendation.id)).where(
            func.date(Recommendation.update_time) == today
        )
    )
    today_records = today_count.scalar()

    # 查询用户数量
    user_count = await db.execute(
        select(func.count(func.distinct(Recommendation.user_id)))
    )
    distinct_users = user_count.scalar()

    # 检查Stacking模型文件是否存在（现在使用的是效果最好的Stacking模型）
    stacking_model_exists = os.path.exists(settings.stacking_ensemble_path)
    # 同时检查SVD模型文件，确保兼容性
    svd_model_exists = os.path.exists(settings.svd_model_path)
    encoders_exists = os.path.exists(os.path.join(os.path.dirname(settings.svd_model_path), "encoders.pkl"))

    return {
        "cache_info": {
            "total_records": total_records,
            "today_records": today_records,
            "distinct_users": distinct_users,
            "latest_date": today.strftime("%Y-%m-%d"),
            "model_version": "stacking_ensemble_pre.pkl"  # 更新为当前使用的模型版本
        },
        "model_info": {
            "primary_model": "Stacking集成模型",
            "stacking_model_exists": stacking_model_exists,
            "svd_model_exists": svd_model_exists,
            "encoders_file_exists": encoders_exists,
            "stacking_model_path": settings.stacking_ensemble_path,
            "svd_model_path": settings.svd_model_path
        },
        "status": "ready" if total_records > 0 and stacking_model_exists and encoders_exists else "not_ready"
    }
