"""
电影 API 路由。
处理电影查询、搜索和分页。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from app.dependencies import get_db
from app.schemas.movie import MovieResponse, MovieListResponse
from app.models.movie import Movie
from app.models.category import Category


router = APIRouter()


@router.get("/", response_model=MovieListResponse)
async def get_movies(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词（标题/导演/演员）"),
    category: Optional[str] = Query(None, description="分类筛选"),
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="最低评分"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取电影列表（支持分页、搜索和筛选）。

    - **page**: 页码（从1开始）
    - **page_size**: 每页数量（1-100）
    - **search**: 搜索关键词
    - **category**: 分类筛选
    - **min_rating**: 最低评分筛选
    """
    # 构建查询
    stmt = select(Movie)

    # 搜索条件
    if search:
        search_pattern = f"%{search}%"
        stmt = stmt.where(
            or_(
                Movie.title_cn.like(search_pattern),
                Movie.title_en.like(search_pattern),
                Movie.director.like(search_pattern),
                Movie.actors.like(search_pattern)
            )
        )

    # 评分筛选
    if min_rating is not None:
        stmt = stmt.where(Movie.avg_rating >= min_rating)

    # 获取总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # 分页
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    # 执行查询
    result = await db.execute(stmt)
    movies = result.scalars().all()

    # 为每部电影加载分类
    movie_responses = []
    for movie in movies:
        # 获取分类
        category_stmt = select(Category).where(Category.movie_id == movie.id)
        category_result = await db.execute(category_stmt)
        categories = [cat.name for cat in category_result.scalars().all()]

        movie_dict = {
            "id": movie.id,
            "title_cn": movie.title_cn,
            "title_en": movie.title_en,
            "poster_image": movie.poster_image,
            "banner_image": movie.banner_image,
            "director": movie.director,
            "actors": movie.actors,
            "description": movie.description,
            "release_year": movie.release_year,
            "avg_rating": movie.avg_rating,
            "categories": categories
        }
        movie_responses.append(MovieResponse(**movie_dict))

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return MovieListResponse(
        items=movie_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: int, db: AsyncSession = Depends(get_db)):
    """
    获取单个电影的详细信息。

    - **movie_id**: 电影 ID
    """
    stmt = select(Movie).where(Movie.id == movie_id)
    result = await db.execute(stmt)
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 获取分类
    category_stmt = select(Category).where(Category.movie_id == movie.id)
    category_result = await db.execute(category_stmt)
    categories = [cat.name for cat in category_result.scalars().all()]

    return MovieResponse(
        id=movie.id,
        title_cn=movie.title_cn,
        title_en=movie.title_en,
        poster_image=movie.poster_image,
        banner_image=movie.banner_image,
        director=movie.director,
        actors=movie.actors,
        description=movie.description,
        release_year=movie.release_year,
        avg_rating=movie.avg_rating,
        categories=categories
    )


@router.get("/trending/hot", response_model=list[MovieResponse])
async def get_hot_movies(
    limit: int = Query(10, ge=1, le=50, description="返回数量"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取热门电影列表。

    按平均评分排序，返回评分最高的电影。
    """
    stmt = select(Movie).order_by(Movie.avg_rating.desc()).limit(limit)
    result = await db.execute(stmt)
    movies = result.scalars().all()

    movie_responses = []
    for movie in movies:
        category_stmt = select(Category).where(Category.movie_id == movie.id)
        category_result = await db.execute(category_stmt)
        categories = [cat.name for cat in category_result.scalars().all()]

        movie_responses.append(MovieResponse(
            id=movie.id,
            title_cn=movie.title_cn,
            title_en=movie.title_en,
            poster_image=movie.poster_image,
            banner_image=movie.banner_image,
            director=movie.director,
            actors=movie.actors,
            description=movie.description,
            release_year=movie.release_year,
            avg_rating=movie.avg_rating,
            categories=categories
        ))

    return movie_responses
