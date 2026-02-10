"""
评论 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.services.comment_service import comment_service
from app.schemas.comment import CommentCreate, CommentResponse, CommentListResponse
from app.schemas.user import UserResponse
from app.models.comment import Comment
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
    try:
        comment = await comment_service.create_comment(
            db, user_id=current_user.id, obj_in=comment_data
        )

        # 手动构造响应（包含用户信息）
        user_data = UserResponse.model_validate(current_user)
        return CommentResponse(
            id=comment.id,
            user_id=comment.user_id,
            movie_id=comment.movie_id,
            content=comment.content,
            create_time=comment.create_time,
            user=user_data
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/", response_model=CommentListResponse)
async def get_comments(
    movie_id: int = Query(..., description="电影 ID"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取电影评论列表。
    """
    return await comment_service.get_movie_comments_paginated(
        db, movie_id=movie_id, page=page, page_size=page_size
    )


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除评论。

    需要认证。只能删除自己的评论。
    """
    try:
        await comment_service.delete_comment(
            db, comment_id=comment_id, user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此评论"
        )


@router.put("/{comment_id}", response_model=CommentResponse)
async def update_comment(
    comment_id: int,
    content: str = Query(..., min_length=1, max_length=5000, description="新的评论内容"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    修改评论内容。

    需要认证。只能修改自己的评论。
    """
    try:
        comment = await comment_service.update_comment(
            db, comment_id=comment_id, user_id=current_user.id, content=content
        )
        return CommentResponse.model_validate(comment)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此评论"
        )
