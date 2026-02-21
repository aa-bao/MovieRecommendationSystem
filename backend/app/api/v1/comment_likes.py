"""
评论点赞 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.services.comment_like_service import comment_like_service
from app.models.user import User


router = APIRouter()


@router.post("/{rating_id}/like", status_code=status.HTTP_200_OK)
async def toggle_comment_like(
    rating_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    切换评论的点赞状态。

    需要认证。如果已点赞则取消点赞，否则点赞。

    - **rating_id**: 评论 ID

    Returns:
        包含点赞状态和点赞数的响应
    """
    try:
        liked = await comment_like_service.toggle_comment_like(
            db, user_id=current_user.id, rating_id=rating_id
        )
        like_count = await comment_like_service.get_comment_like_count(
            db, rating_id=rating_id
        )
        return {
            "success": True,
            "data": {
                "liked": liked,
                "like_count": like_count
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{rating_id}/like-status", status_code=status.HTTP_200_OK)
async def get_comment_like_status(
    rating_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户对评论的点赞状态。

    需要认证。

    - **rating_id**: 评论 ID

    Returns:
        包含点赞状态和点赞数的响应
    """
    try:
        liked = await comment_like_service.get_comment_like_status(
            db, user_id=current_user.id, rating_id=rating_id
        )
        like_count = await comment_like_service.get_comment_like_count(
            db, rating_id=rating_id
        )
        return {
            "success": True,
            "data": {
                "liked": liked,
                "like_count": like_count
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
