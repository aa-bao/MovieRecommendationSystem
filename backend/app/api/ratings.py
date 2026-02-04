"""
评分 API 路由。
处理用户对电影的评分和评论。
"""
import time
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc

from app.dependencies import get_db, get_current_user
from app.schemas.rating import RatingCreate, RatingResponse
from app.models.rating import Rating
from app.models.movie import Movie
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
    # 检查电影是否存在
    movie_stmt = select(Movie).where(Movie.id == rating_data.movie_id)
    movie_result = await db.execute(movie_stmt)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 检查是否已有评分
    existing_stmt = select(Rating).where(
        and_(
            Rating.user_id == current_user.id,
            Rating.movie_id == rating_data.movie_id
        )
    )
    existing_result = await db.execute(existing_stmt)
    existing_rating = existing_result.scalar_one_or_none()

    if existing_rating:
        # 更新已有评分
        existing_rating.rating = rating_data.rating
        # 如果提供了评论，则更新评论（虽然现在评论是独立的，但为了兼容性保留）
        if rating_data.comment is not None:
             existing_rating.comment = rating_data.comment
             
        await db.commit()
        await db.refresh(existing_rating)

        # 更新电影平均评分
        await _update_movie_avg_rating(db, rating_data.movie_id)

        return existing_rating

    # 创建新评分
    new_rating = Rating(
        user_id=current_user.id,
        movie_id=rating_data.movie_id,
        rating=rating_data.rating,
        comment=rating_data.comment or "", # 确保 comment 不为 None
        timestamp=int(time.time())
    )

    db.add(new_rating)
    await db.commit()
    await db.refresh(new_rating)

    # 更新电影平均评分
    await _update_movie_avg_rating(db, rating_data.movie_id)

    return new_rating


@router.get("/", response_model=dict)
async def get_movie_ratings(
    movie_id: Optional[int] = Query(None, description="电影 ID"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    获取评分列表。

    - **movie_id**: 筛选指定电影的评分（可选）
    - **page**: 页码
    - **page_size**: 每页数量
    """
    from sqlalchemy.orm import joinedload
    from sqlalchemy import func

    # Base query
    stmt = select(Rating).options(joinedload(Rating.movie))

    if movie_id is not None:
        stmt = stmt.where(Rating.movie_id == movie_id)

    # Count total
    # 使用 select(func.count()) 替代 count_stmt
    # 修复：直接计算符合条件的行数，避免子查询带来的问题
    count_stmt = select(func.count()).where(Rating.user_id == current_user.id)
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # Pagination
    # 使用 selectinload 替代 joinedload 以避免笛卡尔积问题
    from sqlalchemy.orm import selectinload
    stmt = select(Rating).options(selectinload(Rating.movie)).where(Rating.user_id == current_user.id)
    stmt = stmt.order_by(desc(Rating.id)).offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(stmt)
    ratings = result.scalars().all()

    # Manual mapping
    items = []
    for r in ratings:
        movie_title = None
        movie_poster = None
        if r.movie:
            movie_title = r.movie.title_cn or r.movie.title_en
            movie_poster = r.movie.poster_image
        
        items.append({
            "id": r.id,
            "user_id": r.user_id,
            "movie_id": r.movie_id,
            "rating": r.rating,
            "comment": r.comment,
            "like_count": r.like_count,
            "timestamp": r.timestamp,
            "movie_title": movie_title,
            "movie_poster": movie_poster
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/my-ratings", response_model=dict)
async def get_my_ratings(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户的评分列表。

    需要认证。
    """
    from sqlalchemy.orm import selectinload
    from sqlalchemy import func

    # Count total
    count_stmt = select(func.count()).where(Rating.user_id == current_user.id)
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # Pagination
    stmt = select(Rating).options(selectinload(Rating.movie)).where(Rating.user_id == current_user.id)
    stmt = stmt.order_by(desc(Rating.id)).offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(stmt)
    ratings = result.scalars().all()

    # Manual mapping
    items = []
    for r in ratings:
        movie_title = None
        movie_poster = None
        if r.movie:
            movie_title = r.movie.title_cn or r.movie.title_en
            movie_poster = r.movie.poster_image
        
        items.append({
            "id": r.id,
            "user_id": r.user_id,
            "movie_id": r.movie_id,
            "rating": r.rating,
            "comment": r.comment,
            "like_count": r.like_count,
            "timestamp": r.timestamp,
            "movie_title": movie_title,
            "movie_poster": movie_poster
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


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
    stmt = select(Rating).where(
        and_(
            Rating.user_id == current_user.id,
            Rating.movie_id == movie_id
        )
    )
    result = await db.execute(stmt)
    rating = result.scalar_one_or_none()
    return rating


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
    stmt = select(Rating).where(Rating.id == rating_id)
    result = await db.execute(stmt)
    rating = result.scalar_one_or_none()

    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评分不存在"
        )

    if rating.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此评分"
        )

    movie_id = rating.movie_id

    await db.delete(rating)
    await db.commit()

    # 更新电影平均评分
    await _update_movie_avg_rating(db, movie_id)


async def _update_movie_avg_rating(db: AsyncSession, movie_id: int) -> None:
    """更新电影的平均评分。"""
    from sqlalchemy import func

    stmt = select(func.avg(Rating.rating)).where(Rating.movie_id == movie_id)
    result = await db.execute(stmt)
    avg_rating = result.scalar()

    if avg_rating is None:
        avg_rating = 0.0

    update_stmt = select(Movie).where(Movie.id == movie_id)
    movie_result = await db.execute(update_stmt)
    movie = movie_result.scalar_one_or_none()

    if movie:
        movie.avg_rating = float(avg_rating)
        await db.commit()
