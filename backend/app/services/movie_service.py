"""
电影服务层。

处理电影相关的业务逻辑。
"""
from typing import List, Optional, Dict, Any

from sqlalchemy import select, func, or_, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import movie_crud
from app.models.movie import Movie
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieService:
    """电影业务逻辑服务。"""

    async def get_movies_paginated(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        min_rating: Optional[float] = None,
        category: Optional[str] = None,
        year: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取电影列表（分页、搜索、筛选）。

        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页数量
            search: 搜索关键词
            min_rating: 最低评分

        Returns:
            包含电影列表和分页信息的字典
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
            # 根据匹配度排序：标题完全匹配 > 标题前缀匹配 > 其他匹配
            stmt = stmt.order_by(
                # 标题完全匹配
                case(
                    (Movie.title_cn == search, 0),
                    (Movie.title_cn.like(f"{search}%"), 1),
                    (Movie.title_cn.like(search_pattern), 2),
                    (Movie.title_en == search, 3),
                    (Movie.title_en.like(f"{search}%"), 4),
                    (Movie.title_en.like(search_pattern), 5),
                    (Movie.director.like(search_pattern), 6),
                    (Movie.actors.like(search_pattern), 7),
                    else_=8
                )
            )

        # 评分筛选 - 从 rating JSON 字段中获取 average_rating
        if min_rating is not None:
            stmt = stmt.where(func.json_extract(Movie.rating, "$.average_rating") >= min_rating)

        # 分类筛选
        if category:
            stmt = stmt.where(Movie.genres.like(f"%{category}%"))

        # 年代筛选 - 根据年份范围筛选
        if year:
            year_ranges = {
                "2020年代": (2020, 2029),
                "2010年代": (2010, 2019),
                "2000年代": (2000, 2009),
                "90年代": (1990, 1999),
                "80年代": (1980, 1989),
                "更早": (0, 1979)
            }
            if year in year_ranges:
                start_year, end_year = year_ranges[year]
                stmt = stmt.where(
                    Movie.release_year >= start_year,
                    Movie.release_year <= end_year
                )

        # 获取总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total = total_result.scalar()

        # 分页
        skip = (page - 1) * page_size
        stmt = stmt.offset(skip).limit(page_size)

        # 执行查询
        result = await db.execute(stmt)
        movies = result.scalars().all()

        # 构建返回数据
        items = []
        for movie in movies:
            items.append({
                "id": movie.id,
                "title_cn": movie.title_cn,
                "title_en": movie.title_en,
                "poster_image": movie.poster_image,
                "director": movie.director,
                "writer": movie.writer,
                "actors": movie.actors,
                "description": movie.description,
                "release_year": movie.release_year,
                "country": movie.country,
                "language": movie.language,
                "duration": movie.duration,
                "rating": movie.rating,
                "genres": movie.genres,  # 使用 genres 字段代替 categories
                "video_urls": movie.video_urls
            })

        total_pages = (total + page_size - 1) // page_size if total > 0 else 0

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }

    async def get_movie_by_id(
        self,
        db: AsyncSession,
        *,
        movie_id: int
    ) -> Dict[str, Any]:
        """
        获取单个电影的详细信息。

        Args:
            db: 数据库会话
            movie_id: 电影 ID

        Returns:
            电影详细信息字典

        Raises:
            ValueError: 电影不存在时
        """
        movie = await movie_crud.get(db, movie_id)
        if not movie:
            raise ValueError("电影不存在")

        return {
            "id": movie.id,
            "title_cn": movie.title_cn,
            "title_en": movie.title_en,
            "poster_image": movie.poster_image,
            "banner_image": movie.banner_image,
            "director": movie.director,
            "writer": movie.writer,
            "actors": movie.actors,
            "description": movie.description,
            "release_year": movie.release_year,
            "country": movie.country,
            "language": movie.language,
            "duration": movie.duration,
            "rating": movie.rating,
            "genres": movie.genres,
            "video_urls": movie.video_urls
        }

    async def get_hot_movies(
        self,
        db: AsyncSession,
        *,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        获取热门电影列表。

        Args:
            db: 数据库会话
            limit: 返回数量

        Returns:
            热门电影列表
        """
        movies = await movie_crud.get_popular(db, limit=limit)

        items = []
        for movie in movies:
            items.append({
                "id": movie.id,
                "title_cn": movie.title_cn,
                "title_en": movie.title_en,
                "poster_image": movie.poster_image,
                "director": movie.director,
                "writer": movie.writer,
                "actors": movie.actors,
                "description": movie.description,
                "release_year": movie.release_year,
                "country": movie.country,
                "language": movie.language,
                "duration": movie.duration,
                "rating": movie.rating,
                "genres": movie.genres,
                "video_urls": movie.video_urls
            })

        return items

    async def create_movie(
        self,
        db: AsyncSession,
        *,
        obj_in: MovieCreate
    ) -> Movie:
        """
        创建电影（管理员功能）。

        Args:
            db: 数据库会话
            obj_in: 创建数据

        Returns:
            创建的电影对象
        """
        # 创建电影 - 现在包含 genres 字段
        movie_data = obj_in.model_dump(exclude={"categories"})
        movie = Movie(**movie_data)
        db.add(movie)
        await db.commit()
        await db.refresh(movie)

        return movie

    async def update_movie(
        self,
        db: AsyncSession,
        *,
        movie_id: int,
        obj_in: MovieUpdate
    ) -> Movie:
        """
        更新电影（管理员功能）。

        Args:
            db: 数据库会话
            movie_id: 电影 ID
            obj_in: 更新数据

        Returns:
            更新后的电影对象

        Raises:
            ValueError: 电影不存在时
        """
        movie = await movie_crud.get(db, movie_id)
        if not movie:
            raise ValueError("电影不存在")

        # 更新电影基本信息 - 现在包含 genres 字段
        update_data = obj_in.model_dump(exclude_unset=True, exclude={"categories"})
        if update_data:
            for field, value in update_data.items():
                setattr(movie, field, value)
            await db.commit()
            await db.refresh(movie)

        return movie

    async def delete_movie(
        self,
        db: AsyncSession,
        *,
        movie_id: int
    ) -> None:
        """
        删除电影（管理员功能）。

        Args:
            db: 数据库会话
            movie_id: 电影 ID

        Raises:
            ValueError: 电影不存在时
        """
        movie = await movie_crud.get(db, movie_id)
        if not movie:
            raise ValueError("电影不存在")

        await movie_crud.delete(db, id=movie_id)

    async def get_all_genres(self, db: AsyncSession) -> List[str]:
        """
        获取所有电影类型。

        Args:
            db: 数据库会话

        Returns:
            类型名称列表
        """
        stmt = select(Movie.genres).where(Movie.genres.isnot(None))
        result = await db.execute(stmt)
        genres_set = set()
        for row in result.scalars().all():
            if row:
                # 分割类型字符串（如 "剧情/喜剧"）
                genres = row.split("/")
                for genre in genres:
                    genre = genre.strip()
                    if genre:
                        genres_set.add(genre)
        return sorted(list(genres_set))


# 单例实例
movie_service = MovieService()
