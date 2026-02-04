"""
评论 API 路由。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload

from app.dependencies import get_db, get_current_user
from app.schemas.comment import CommentCreate, CommentResponse, CommentListResponse
from app.models.comment import Comment
from app.models.movie import Movie
from app.models.user import User


router = APIRouter()


@router.post("/", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    发布评论。
    
    需要认证。
    """
    # 检查电影是否存在
    movie_stmt = select(Movie).where(Movie.id == comment_data.movie_id)
    movie_result = await db.execute(movie_stmt)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 创建评论
    new_comment = Comment(
        user_id=current_user.id,
        movie_id=comment_data.movie_id,
        content=comment_data.content
    )

    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    
    # 加载用户信息以便返回
    # 注意：new_comment.user 可能还没加载，手动构造响应
    from app.schemas.user import UserResponse
    user_data = UserResponse.model_validate(current_user)
    
    return CommentResponse(
        id=new_comment.id,
        user_id=new_comment.user_id,
        movie_id=new_comment.movie_id,
        content=new_comment.content,
        create_time=new_comment.create_time,
        user=user_data
    )


@router.get("/", response_model=CommentListResponse)
async def get_comments(
    movie_id: int = Query(..., description="电影 ID"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    获取电影评论列表。
    """
    # Base query
    stmt = select(Comment).where(Comment.movie_id == movie_id)
    
    # Count
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    # Pagination & Load User
    stmt = stmt.order_by(desc(Comment.create_time)).offset((page - 1) * page_size).limit(page_size)
    stmt = stmt.options(selectinload(Comment.user))
    
    result = await db.execute(stmt)
    comments = result.scalars().all()
    
    return {
        "items": comments,
        "total": total,
        "page": page,
        "page_size": page_size
    }
