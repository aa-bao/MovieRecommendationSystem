"""
管理员 API 路由。
"""
import os
import time
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin, get_db
from app.crud import movie_crud, user_crud
from app.models.movie import Movie
from app.models.user import User
from app.schemas.user import AdminUserCreate, AdminUserListResponse, UserCreate, UserUpdate
from app.services.admin_service import admin_service
from app.services.user_service import user_service

router = APIRouter()


@router.get("/stats/overview")
async def get_admin_stats(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    return await admin_service.get_overview_stats(db)


@router.get("/users", response_model=dict)
async def get_users_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    is_admin: Optional[bool] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    return await admin_service.get_users_admin(
        db, page=page, page_size=page_size, search=search, is_admin=is_admin, is_active=is_active
    )


@router.post("/users")
async def create_user_admin(
    user_data: AdminUserCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    try:
        user = await user_service.create_user(
            db, obj_in=UserCreate(username=user_data.username, password=user_data.password)
        )
        if user_data.avatar or user_data.is_admin or (user_data.is_active is False):
            user = await user_service.update_user_status(
                db,
                user_id=user.id,
                obj_in=UserUpdate(
                    avatar=user_data.avatar,
                    is_admin=user_data.is_admin,
                    is_active=user_data.is_active,
                ),
            )
        return {"message": "用户创建成功", "user": AdminUserListResponse.model_validate(user)}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/users/{user_id}/avatar")
async def upload_user_avatar_admin(
    user_id: int,
    file: UploadFile = File(...),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    target_user = await user_crud.get(db, user_id)
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed_extensions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="仅支持 jpg/jpeg/png/webp")

    content = await file.read()
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="头像大小不能超过 2MB")

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    upload_dir = os.path.join(base_dir, "uploads", "avatars")
    os.makedirs(upload_dir, exist_ok=True)
    filename = f"avatar_{user_id}_{uuid.uuid4().hex[:8]}{ext}"
    file_path = os.path.join(upload_dir, filename)

    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"头像保存失败: {str(e)}")

    avatar_url = f"/uploads/avatars/{filename}?t={int(time.time())}"
    updated_user = await user_service.update_avatar(db, user_id=user_id, avatar_url=avatar_url)
    return {
        "message": "头像上传成功",
        "url": avatar_url,
        "user": AdminUserListResponse.model_validate(updated_user),
    }


@router.put("/users/{user_id}")
async def update_user_admin(
    user_id: int,
    user_update: UserUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    try:
        user = await admin_service.update_user_admin(
            db, user_id=user_id, obj_in=user_update, current_admin_id=current_admin.id
        )
        return {"message": "用户更新成功", "user": AdminUserListResponse.model_validate(user)}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/users/{user_id}")
async def delete_user_admin(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    try:
        await admin_service.delete_user_admin(db, user_id=user_id, current_admin_id=current_admin.id)
        return {"message": "用户删除成功"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/ratings")
async def get_ratings_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    movie_name: Optional[str] = Query(None),
    username: Optional[str] = Query(None),
    review_status: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    return await admin_service.get_ratings_admin(
        db,
        page=page,
        page_size=page_size,
        movie_name=movie_name,
        username=username,
        review_status=review_status,
        keyword=keyword,
    )


@router.put("/ratings/{rating_id}/moderate")
async def moderate_rating_admin(
    rating_id: int,
    payload: dict,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    action = (payload or {}).get("action")
    if not action:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="缺少 action 参数")
    try:
        result = await admin_service.moderate_rating_admin(db, rating_id=rating_id, action=action)
        return {"message": "审核操作成功", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/ratings/moderate/batch")
async def moderate_ratings_batch_admin(
    payload: dict,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    rating_ids = (payload or {}).get("rating_ids") or []
    action = (payload or {}).get("action")
    if not rating_ids or not action:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="缺少 rating_ids 或 action 参数")
    try:
        result = await admin_service.moderate_ratings_batch_admin(db, rating_ids=rating_ids, action=action)
        return {"message": "批量审核完成", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/ratings/{rating_id}")
async def delete_rating_admin(
    rating_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    try:
        await admin_service.delete_rating_admin(db, rating_id=rating_id)
        return {"message": "评分删除成功"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/movies")
async def get_movies_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    title_cn: Optional[str] = Query(None),
    title_en: Optional[str] = Query(None),
    director: Optional[str] = Query(None),
    release_year: Optional[int] = Query(None),
    avg_rating: Optional[float] = Query(None),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    from app.models.user_history import UserHistory

    stmt = select(Movie)
    if title_cn:
        stmt = stmt.where(Movie.title_cn.like(f"%{title_cn}%"))
    if title_en:
        stmt = stmt.where(Movie.title_en.like(f"%{title_en}%"))
    if director:
        stmt = stmt.where(Movie.director.like(f"%{director}%"))
    if release_year:
        stmt = stmt.where(Movie.release_year == release_year)
    if avg_rating:
        stmt = stmt.where(func.json_extract(Movie.rating, "$.average_rating") >= avg_rating)

    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
    stmt = stmt.order_by(Movie.id.desc()).offset((page - 1) * page_size).limit(page_size)
    movies = (await db.execute(stmt)).scalars().all()

    items = []
    for movie in movies:
        watch_count_stmt = select(func.count()).where(
            UserHistory.movie_id == movie.id, UserHistory.behavior_type == "watch"
        )
        watch_count = (await db.execute(watch_count_stmt)).scalar() or 0
        items.append(
            {
                "id": movie.id,
                "title_cn": movie.title_cn,
                "title_en": movie.title_en,
                "director": movie.director,
                "actors": movie.actors,
                "release_year": movie.release_year,
                "description": movie.description,
                "poster_image": movie.poster_image,
                "banner_image": movie.banner_image,
                "rating": movie.rating,
                "genres": movie.genres,
                "video_urls": movie.video_urls,
                "watch_count": watch_count,
            }
        )

    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/movies")
async def create_movie_admin(
    movie_data: dict,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    try:
        movie = await movie_crud.create(db, obj_in=movie_data)
        return {"message": "电影创建成功", "id": movie.id, "data": {"id": movie.id}}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"创建电影失败: {str(e)}")


@router.put("/movies/{movie_id}")
async def update_movie_admin(
    movie_id: int,
    movie_data: dict,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    existing_movie = await movie_crud.get(db, movie_id)
    if not existing_movie:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="电影不存在")
    try:
        await movie_crud.update(db, db_obj=existing_movie, obj_in=movie_data)
        return {"message": "电影更新成功"}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"更新电影失败: {str(e)}")


@router.delete("/movies/{movie_id}")
async def delete_movie_admin(
    movie_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    existing_movie = await movie_crud.get(db, movie_id)
    if not existing_movie:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="电影不存在")
    try:
        await movie_crud.delete(db, id=movie_id)
        return {"message": "电影删除成功"}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"删除电影失败: {str(e)}")
