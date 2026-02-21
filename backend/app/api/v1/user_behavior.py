"""
用户历史 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.services.user_history_service import user_history_service
from app.schemas.user_behavior import UserHistoryCreate, UserHistoryResponse, UserHistoryListResponse
from app.models.user import User


router = APIRouter()


@router.get("/status", response_model=dict)
async def get_user_interaction_status(
    movie_id: int = Query(..., description="电影 ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户对指定电影的交互状态。

    - **movie_id**: 电影 ID
    """
    return await user_history_service.get_interaction_status(
        db, user_id=current_user.id, movie_id=movie_id
    )


@router.post("/", response_model=UserHistoryResponse, status_code=status.HTTP_201_CREATED)
async def record_behavior(
    behavior_data: UserHistoryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    记录用户行为。

    支持的行为类型：
    - **browse**: 浏览
    - **watch**: 观看
    - **collect**: 想看
    - **favorite**: 收藏

    - **movie_id**: 电影 ID
    - **behavior_type**: 行为类型
    """
    try:
        behavior = await user_history_service.record_behavior(
            db, user_id=current_user.id, obj_in=behavior_data
        )
        return UserHistoryResponse.model_validate(behavior)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_behavior(
    movie_id: int = Query(..., description="电影 ID"),
    behavior_type: str = Query(..., description="行为类型"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除用户行为（例如取消收藏）。

    - **movie_id**: 电影 ID
    - **behavior_type**: 行为类型
    """
    try:
        await user_history_service.delete_behavior(
            db, user_id=current_user.id, movie_id=movie_id, behavior_type=behavior_type
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/", response_model=UserHistoryListResponse)
async def get_user_behaviors(
    behavior_type: Optional[str] = Query(None, description="筛选行为类型"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户的行为历史。

    - **behavior_type**: 筛选特定行为类型（可选）
    - **page**: 页码
    - **page_size**: 每页数量
    """
    return await user_history_service.get_behaviors_paginated(
        db, user_id=current_user.id, behavior_type=behavior_type, page=page, page_size=page_size
    )


@router.get("/stats")
async def get_behavior_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户行为统计。

    返回各类行为的数量统计。
    """
    return await user_history_service.get_behavior_stats(
        db, user_id=current_user.id
    )


@router.get("/tabs")
async def get_behavior_tabs(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户行为标签页数据（统一接口）。

    同时返回四个 tab 的数据：
    - collects: 待看片单（collect 行为）
    - favorites: 我的收藏（favorite 行为）
    - watches: 已看过（watch 行为）
    - histories: 历史记录（browse 行为）

    - **page**: 页码
    - **page_size**: 每页数量
    """
    try:
        return await user_history_service.get_behavior_tabs(
            db, user_id=current_user.id, page=page, page_size=page_size
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取标签页数据失败: {str(e)}")
