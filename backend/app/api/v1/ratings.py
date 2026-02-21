"""
评分 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, get_current_user_optional
from app.services.rating_service import rating_service
from app.schemas.rating import RatingCreate, RatingResponse
from app.models.user import User


router = APIRouter()


@router.post("/", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
async def create_rating(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    创建评分或更新已有评分。

    需要认证。
    如果用户已对该电影评分，则更新已有评分。

    - **movie_id**: 电影 ID
    - **rating**: 评分（0-5）
    - **comment**: 评论内容（可选）
    """
    try:
        rating = await rating_service.create_rating(
            db, user_id=current_user.id, rating_data=rating_data
        )
        return rating
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/my-ratings", response_model=dict)
async def get_my_ratings(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户的评分列表。

    需要认证。
    """
    return await rating_service.get_user_ratings_paginated(
        db, user_id=current_user.id, page=page, page_size=page_size
    )


@router.get("/my-rating", response_model=RatingResponse | None)
async def get_my_movie_rating(
    movie_id: int = Query(..., description="电影 ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户对指定电影的评分。

    需要认证。如果未评分返回 null。
    """
    return await rating_service.get_user_rating_for_movie(
        db, user_id=current_user.id, movie_id=movie_id
    )


@router.get("/{movie_id}/distribution", response_model=dict)
async def get_rating_distribution(
    movie_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    获取指定电影的评分分布统计。

    不需要认证。
    返回各星级的百分比分布和总评分数。
    """
    return await rating_service.get_rating_distribution(
        db, movie_id=movie_id
    )


@router.get("/movie/{movie_id}", response_model=dict)
async def get_movie_ratings(
    movie_id: int,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取指定电影的评分列表（分页）。

    不需要认证。如果用户已登录，返回用户对评论的点赞状态。

    - **movie_id**: 电影 ID
    - **page**: 页码（从1开始）
    - **page_size**: 每页数量
    """
    current_user_id = current_user.id if current_user else None
    return await rating_service.get_movie_ratings_paginated(
        db,
        movie_id=movie_id,
        page=page,
        page_size=page_size,
        current_user_id=current_user_id
    )


@router.delete("/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rating(
    rating_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除评分。

    需要认证。只能删除自己的评分。
    """
    try:
        await rating_service.delete_rating(
            db, rating_id=rating_id, user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此评分"
        )
