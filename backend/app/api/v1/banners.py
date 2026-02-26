"""
轮播图 API 路由（薄层）。

基于 Movie 表的轮播图功能。
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_admin
from app.models.movie import Movie
from app.models.user import User
from app.schemas.movie import MovieResponse, MovieUpdate
from app.crud import movie_crud


router = APIRouter()


@router.get("/", response_model=dict)
async def get_banners_admin(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="筛选启用状态"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员获取轮播图列表（显示所有电影，支持分页和筛选）。
    """
    stmt = select(Movie)
    
    if is_active is not None:
        stmt = stmt.where(Movie.is_banner == is_active)
    
    # 获取总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    # 排序和分页：已设置为轮播图的按 banner_order 排序，其他的按 id 排序
    stmt = stmt.order_by(
        Movie.is_banner.desc(),
        Movie.banner_order.asc(),
        Movie.id.desc()
    )
    skip = (page - 1) * page_size
    stmt = stmt.offset(skip).limit(page_size)
    
    # 执行查询
    result = await db.execute(stmt)
    movies = result.scalars().all()
    
    items = []
    for movie in movies:
        items.append({
            "id": movie.id,
            "title_cn": movie.title_cn,
            "title_en": movie.title_en,
            "poster_image": movie.poster_image,
            "banner_image": movie.banner_image,
            "is_banner": movie.is_banner,
            "banner_order": movie.banner_order,
            "release_year": movie.release_year,
            "director": movie.director,
        })
    
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/active", response_model=list[dict])
async def get_active_banners(
    limit: int = Query(10, ge=1, le=20, description="数量限制"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取启用的轮播图列表（用于首页展示，无需管理员权限）。
    """
    stmt = select(Movie).where(
        Movie.is_banner == True,
        Movie.banner_image.isnot(None)
    ).order_by(Movie.banner_order.asc()).limit(limit)
    
    result = await db.execute(stmt)
    movies = result.scalars().all()
    
    items = []
    for movie in movies:
        items.append({
            "id": movie.id,
            "title_cn": movie.title_cn,
            "title_en": movie.title_en,
            "poster_image": movie.poster_image,
            "banner_image": movie.banner_image,
            "description": movie.description,
            "genres": movie.genres,
        })
    
    return items


@router.post("/{movie_id}/set-banner")
async def set_movie_as_banner(
    movie_id: int,
    banner_order: int = Query(0, ge=0, description="轮播图排序"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    将电影设置为轮播图。
    """
    movie = await movie_crud.get(db, movie_id)
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )
    
    # 更新轮播图配置
    movie.is_banner = True
    movie.banner_order = banner_order
    
    await db.commit()
    await db.refresh(movie)
    
    return {"message": "已设置为轮播图", "data": {"id": movie.id, "banner_order": movie.banner_order}}


@router.put("/{movie_id}/update-banner")
async def update_banner_config(
    movie_id: int,
    banner_order: int = Query(0, ge=0, description="轮播图排序"),
    is_active: bool = Query(True, description="是否启用"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    更新轮播图配置。
    """
    movie = await movie_crud.get(db, movie_id)
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )
    
    # 更新配置
    movie.is_banner = is_active
    movie.banner_order = banner_order
    
    await db.commit()
    await db.refresh(movie)
    
    return {"message": "轮播图配置更新成功", "data": {"id": movie.id, "is_banner": movie.is_banner, "banner_order": movie.banner_order}}


@router.delete("/{movie_id}/remove-banner")
async def remove_movie_from_banner(
    movie_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    将电影从轮播图中移除。
    """
    movie = await movie_crud.get(db, movie_id)
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )
    
    movie.is_banner = False
    movie.banner_order = 0
    
    await db.commit()
    
    return {"message": "已从轮播图中移除"}


@router.post("/reorder")
async def reorder_banners_admin(
    movie_ids: list[int],
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    批量更新轮播图排序。

    Args:
        movie_ids: 按新顺序排列的电影ID列表
    """
    try:
        for idx, movie_id in enumerate(movie_ids):
            movie = await movie_crud.get(db, movie_id)
            if movie:
                movie.banner_order = idx
        
        await db.commit()
        return {"message": "轮播图排序更新成功"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"更新轮播图排序失败: {str(e)}"
        )
