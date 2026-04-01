"""
电影 API 路由（薄层）。

仅处理 HTTP 请求/响应，业务逻辑在服务层。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_admin
from app.services.movie_service import movie_service
from app.schemas.movie import MovieResponse, MovieListResponse, MovieCreate, MovieUpdate
from app.models.user import User


router = APIRouter()


@router.get("/", response_model=MovieListResponse)
async def get_movies(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词（标题/导演/演员）"),
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="最低评分"),
    category: Optional[str] = Query(None, description="分类筛选（如：动作、喜剧）"),
    year: Optional[str] = Query(None, description="年代筛选（如：2020年代、2010年代）"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取电影列表（支持分页、搜索和筛选）。

    - **page**: 页码（从1开始）
    - **page_size**: 每页数量（1-100）
    - **search**: 搜索关键词
    - **min_rating**: 最低评分筛选
    - **category**: 分类筛选
    - **year**: 年代筛选
    """
    return await movie_service.get_movies_paginated(
        db, page=page, page_size=page_size, search=search, min_rating=min_rating,
        category=category, year=year
    )


@router.get("/genres")
async def get_genres(
    db: AsyncSession = Depends(get_db)
):
    """
    获取所有电影类型。

    返回电影库中存在的所有类型名称列表。
    """
    genres = await movie_service.get_all_genres(db)
    return {"data": genres}


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(
    movie_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    获取单个电影的详细信息。

    - **movie_id**: 电影 ID
    """
    try:
        return await movie_service.get_movie_by_id(db, movie_id=movie_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/trending/hot", response_model=list[MovieResponse])
@router.get("/hot", response_model=list[MovieResponse])
async def get_hot_movies(
    limit: int = Query(10, ge=1, le=50, description="返回数量"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取热门电影列表。

    按平均评分排序，返回评分最高的电影。
    """
    return await movie_service.get_hot_movies(db, limit=limit)


# 管理员端点
@router.post("/", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
async def create_movie(
    movie_data: MovieCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    创建电影（管理员功能）。

    需要管理员权限。
    """
    movie = await movie_service.create_movie(db, obj_in=movie_data)
    return MovieResponse.model_validate(movie)


@router.put("/{movie_id}", response_model=MovieResponse)
async def update_movie(
    movie_id: int,
    movie_data: MovieUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    更新电影（管理员功能）。

    需要管理员权限。
    """
    try:
        movie = await movie_service.update_movie(
            db, movie_id=movie_id, obj_in=movie_data
        )
        return MovieResponse.model_validate(movie)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(
    movie_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    删除电影（管理员功能）。

    需要管理员权限。
    """
    try:
        await movie_service.delete_movie(db, movie_id=movie_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
