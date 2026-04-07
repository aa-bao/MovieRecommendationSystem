"""
评分 API 路由。
"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_user_optional, get_db
from app.models.user import User
from app.schemas.rating import RatingCreate, RatingResponse
from app.services.rating_service import rating_service

router = APIRouter()


@router.post("/", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
async def create_rating(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await rating_service.create_rating(db, user_id=current_user.id, rating_data=rating_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/my-ratings", response_model=dict)
async def get_my_ratings(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await rating_service.get_user_ratings_paginated(
        db, user_id=current_user.id, page=page, page_size=page_size
    )


@router.get("/my-rating", response_model=RatingResponse | None)
async def get_my_movie_rating(
    movie_id: int = Query(..., description="电影 ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await rating_service.get_user_rating_for_movie(db, user_id=current_user.id, movie_id=movie_id)


@router.get("/{movie_id}/distribution", response_model=dict)
async def get_rating_distribution(movie_id: int, db: AsyncSession = Depends(get_db)):
    return await rating_service.get_rating_distribution(db, movie_id=movie_id)


@router.get("/movie/{movie_id}", response_model=dict)
async def get_movie_ratings(
    movie_id: int,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(15, ge=1, le=100, description="每页数量"),
    rating_filter: Optional[float] = Query(None, ge=1, le=5, description="按评分筛选(1-5)"),
    sort_by: str = Query("timestamp", pattern="^(timestamp|rating|like_count)$", description="排序字段"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$", description="排序方向"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    current_user_id = current_user.id if current_user else None
    return await rating_service.get_movie_ratings_paginated(
        db,
        movie_id=movie_id,
        page=page,
        page_size=page_size,
        current_user_id=current_user_id,
        rating_filter=rating_filter,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.delete("/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rating(
    rating_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        await rating_service.delete_rating(db, rating_id=rating_id, user_id=current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此评分")
