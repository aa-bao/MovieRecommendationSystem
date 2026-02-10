"""
管理员 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_admin
from app.services.admin_service import admin_service
from app.schemas.user import UserUpdate, AdminUserListResponse
from app.models.user import User


router = APIRouter()


@router.get("/stats/overview")
async def get_admin_stats(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    获取管理员概览统计数据。

    包括：
    - 总用户数
    - 总电影数
    - 总评论数
    - 近30天活跃用户数
    - 会员增长趋势（近7天）
    """
    return await admin_service.get_overview_stats(db)


@router.get("/users", response_model=dict)
async def get_users_admin(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索用户名"),
    is_admin: Optional[bool] = Query(None, description="筛选管理员"),
    is_active: Optional[bool] = Query(None, description="筛选激活状态"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员获取用户列表（支持分页和搜索）。
    """
    return await admin_service.get_users_admin(
        db, page=page, page_size=page_size, search=search,
        is_admin=is_admin, is_active=is_active
    )


@router.put("/users/{user_id}")
async def update_user_admin(
    user_id: int,
    user_update: UserUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员更新用户信息（权限和状态）。
    """
    try:
        user = await admin_service.update_user_admin(
            db, user_id=user_id, obj_in=user_update, current_admin_id=current_admin.id
        )
        return {
            "message": "用户更新成功",
            "user": AdminUserListResponse.model_validate(user)
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/users/{user_id}")
async def delete_user_admin(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员删除用户。
    """
    try:
        await admin_service.delete_user_admin(
            db, user_id=user_id, current_admin_id=current_admin.id
        )
        return {"message": "用户删除成功"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/ratings")
async def get_ratings_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    movie_name: Optional[str] = Query(None, description="搜索电影名称"),
    username: Optional[str] = Query(None, description="搜索用户名"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员获取评分列表。
    """
    return await admin_service.get_ratings_admin(
        db, page=page, page_size=page_size, movie_name=movie_name, username=username
    )


@router.delete("/ratings/{rating_id}")
async def delete_rating_admin(
    rating_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员删除评分。
    """
    try:
        await admin_service.delete_rating_admin(db, rating_id=rating_id)
        return {"message": "评分删除成功"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/comments")
async def get_comments_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    movie_name: Optional[str] = Query(None, description="搜索电影名称"),
    username: Optional[str] = Query(None, description="搜索用户名"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员获取评论列表。
    """
    from app.services.comment_service import comment_service
    from app.models.movie import Movie
    from app.models.user import User as UserModel
    from sqlalchemy import or_
    import asyncio

    # 简化处理：获取所有评论
    comments = await comment_crud.get_multi(db, skip=0, limit=100)

    items = []
    for comment in comments[:page_size]:
        # 获取用户名和电影标题
        user = await user_crud.get(db, comment.user_id)
        movie = await movie_crud.get(db, comment.movie_id)

        items.append({
            "id": comment.id,
            "user_id": comment.user_id,
            "username": user.username if user else "未知用户",
            "movie_id": comment.movie_id,
            "movie_title": movie.title_cn if movie else "未知电影",
            "content": comment.content,
            "create_time": comment.create_time.isoformat() if comment.create_time else None
        })

    return {
        "items": items,
        "total": len(items),
        "page": page,
        "page_size": page_size
    }


@router.delete("/comments/{comment_id}")
async def delete_comment_admin(
    comment_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员删除评论。
    """
    try:
        await comment_crud.delete(db, id=comment_id)
        return {"message": "评论删除成功"}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )
