"""
轮播图 API 路由（薄层）。

单独的轮播图表，关联到电影表，使用电影的海报作为轮播图。
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_admin
from app.models.banner import Banner
from app.models.movie import Movie
from app.models.user import User
from app.schemas.banner import BannerCreate, BannerUpdate, BannerResponse, BannerListResponse
from app.crud import banner_crud, movie_crud


router = APIRouter()


@router.get("/", response_model=BannerListResponse)
async def get_banners_admin(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="筛选启用状态"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员获取轮播图列表（支持分页和筛选）。
    """
    # 构建查询条件
    skip = (page - 1) * page_size

    # 获取总数
    total = await banner_crud.count(db, is_active=is_active)

    # 获取轮播图列表（包含电影信息）
    banners = await banner_crud.get_multi_with_movie_info(
        db,
        skip=skip,
        limit=page_size,
        is_active=is_active
    )

    # 构建响应数据
    items = []
    for banner in banners:
        items.append({
            "id": banner.id,
            "movie_id": banner.movie_id,
            "title_cn": banner.movie.title_cn,
            "title_en": banner.movie.title_en,
            "banner_image": banner.movie.banner_image,
            "release_year": banner.movie.release_year,
            "director": banner.movie.director,
            "is_active": banner.is_active,
            "banner_order": banner.banner_order,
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
    banners = await banner_crud.get_active_banners(db, limit=limit)

    items = []
    for banner in banners:
        items.append({
            "id": banner.id,
            "movie_id": banner.movie_id,
            "title_cn": banner.movie.title_cn,
            "title_en": banner.movie.title_en,
            "banner_image": banner.movie.banner_image,
            "description": banner.movie.description,
            "genres": banner.movie.genres,
        })

    return items


@router.post("/")
async def create_banner(
    banner_in: BannerCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    创建新的轮播图。

    Args:
        banner_in: 轮播图创建数据（包含电影ID、排序、状态）

    Returns:
        创建成功的消息和轮播图数据
    """
    # 检查电影是否存在
    movie = await movie_crud.get(db, banner_in.movie_id)
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 检查该电影是否已在轮播图中
    existing_banner = await banner_crud.get_by_movie_id(db, movie_id=banner_in.movie_id)
    if existing_banner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该电影已在轮播图中"
        )

    # 创建轮播图
    banner = await banner_crud.create(db, obj_in=banner_in)

    return {
        "message": "轮播图创建成功",
        "data": {
            "id": banner.id,
            "movie_id": banner.movie_id,
            "is_active": banner.is_active,
            "banner_order": banner.banner_order
        }
    }


@router.put("/{banner_id}")
async def update_banner(
    banner_id: int,
    banner_in: BannerUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    更新轮播图配置。

    Args:
        banner_id: 轮播图ID
        banner_in: 轮播图更新数据

    Returns:
        更新成功的消息和轮播图数据
    """
    banner = await banner_crud.get(db, banner_id)
    if not banner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="轮播图不存在"
        )

    # 更新轮播图
    updated_banner = await banner_crud.update(db, db_obj=banner, obj_in=banner_in)

    return {
        "message": "轮播图更新成功",
        "data": {
            "id": updated_banner.id,
            "movie_id": updated_banner.movie_id,
            "is_active": updated_banner.is_active,
            "banner_order": updated_banner.banner_order
        }
    }


@router.delete("/{banner_id}")
async def delete_banner(
    banner_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    删除轮播图。

    Args:
        banner_id: 轮播图ID

    Returns:
        删除成功的消息
    """
    banner = await banner_crud.get(db, banner_id)
    if not banner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="轮播图不存在"
        )

    await banner_crud.delete(db, id=banner_id)

    return {"message": "轮播图删除成功"}


@router.post("/reorder")
async def reorder_banners_admin(
    banner_ids: list[int],
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    批量更新轮播图排序。

    Args:
        banner_ids: 按新顺序排列的轮播图ID列表
    """
    try:
        await banner_crud.reorder_banners(db, banner_ids=banner_ids)
        return {"message": "轮播图排序更新成功"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"更新轮播图排序失败: {str(e)}"
        )
