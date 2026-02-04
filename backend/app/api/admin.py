"""
管理员 API 路由。
提供用户管理、电影管理、评论管理和数据统计功能。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete, update, or_
from datetime import datetime, timedelta

from app.dependencies import get_db, get_current_admin
from app.schemas.user import AdminUserListResponse, UserUpdate
from app.schemas.movie import MovieResponse, MovieCreate, MovieUpdate
from app.models.user import User
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.comment import Comment
from app.models.category import Category
from app.models.user_history import UserHistory

router = APIRouter()


# ==================== 数据统计 ====================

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
    # 总用户数
    user_count_result = await db.execute(select(func.count()).select_from(User))
    total_users = user_count_result.scalar()

    # 总电影数
    movie_count_result = await db.execute(select(func.count()).select_from(Movie))
    total_movies = movie_count_result.scalar()

    # 总评论数
    rating_count_result = await db.execute(select(func.count()).select_from(Rating))
    total_ratings = rating_count_result.scalar()

    # 近30天活跃用户数（Rating.timestamp 是 Unix 时间戳）
    thirty_days_ago_timestamp = int((datetime.utcnow() - timedelta(days=30)).timestamp())
    active_users_result = await db.execute(
        select(func.count(func.distinct(Rating.user_id)))
        .where(Rating.timestamp >= thirty_days_ago_timestamp)
    )
    active_users_30d = active_users_result.scalar()

    # 近7天新注册用户
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    new_users_7d_result = await db.execute(
        select(func.count()).select_from(User)
        .where(User.create_time >= seven_days_ago)
    )
    new_users_7d = new_users_7d_result.scalar()

    # 近7天每日新注册用户趋势
    daily_new_users = []
    for i in range(7):
        date = (datetime.utcnow() - timedelta(days=6-i)).date()
        next_date = date + timedelta(days=1)

        count_result = await db.execute(
            select(func.count()).select_from(User)
            .where(User.create_time >= date)
            .where(User.create_time < next_date)
        )
        count = count_result.scalar()

        daily_new_users.append({
            "date": date.isoformat(),
            "count": count
        })

    # 热门电影 TOP 10
    hot_movies_result = await db.execute(
        select(Movie)
        .order_by(Movie.avg_rating.desc())
        .limit(10)
    )
    hot_movies = hot_movies_result.scalars().all()

    return {
        "total_users": total_users,
        "total_movies": total_movies,
        "total_ratings": total_ratings,
        "active_users_30d": active_users_30d,
        "new_users_7d": new_users_7d,
        "daily_new_users_7d": daily_new_users,
        "hot_movies": [
            {
                "id": m.id,
                "title_cn": m.title_cn,
                "title_en": m.title_en,
                "avg_rating": m.avg_rating
            }
            for m in hot_movies
        ]
    }


# ==================== 用户管理 ====================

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
    # 构建查询
    stmt = select(User)

    # 搜索条件
    if search:
        stmt = stmt.where(User.username.like(f"%{search}%"))

    # 筛选条件
    if is_admin is not None:
        stmt = stmt.where(User.is_admin == is_admin)
    if is_active is not None:
        stmt = stmt.where(User.is_active == is_active)

    # 获取总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # 分页
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size).order_by(User.id.desc())

    # 执行查询
    result = await db.execute(stmt)
    users = result.scalars().all()

    # 为每个用户加载统计信息
    user_responses = []
    for user in users:
        # 评分数量
        ratings_count_result = await db.execute(
            select(func.count()).select_from(Rating).where(Rating.user_id == user.id)
        )
        ratings_count = ratings_count_result.scalar()

        # 行为记录数量
        behaviors_count_result = await db.execute(
            select(func.count()).select_from(UserHistory).where(UserHistory.user_id == user.id)
        )
        behaviors_count = behaviors_count_result.scalar() or 0

        user_responses.append(AdminUserListResponse(
            id=user.id,
            username=user.username,
            avatar=user.avatar,
            create_time=user.create_time,
            is_admin=user.is_admin,
            is_active=user.is_active,
            ratings_count=ratings_count,
            behaviors_count=behaviors_count
        ))

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": user_responses,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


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
    # 查找用户
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 不能修改自己的状态
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能修改自己的状态"
        )

    # 更新字段
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return {"message": "用户更新成功", "user": AdminUserListResponse.model_validate(user)}


@router.delete("/users/{user_id}")
async def delete_user_admin(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员删除用户。
    """
    # 不能删除自己
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己"
        )

    # 使用新的session，完全隔离ORM操作
    from sqlalchemy import text
    from app.db.session import async_session_factory

    async with async_session_factory() as delete_session:
        try:
            # 先检查用户是否存在
            result = await delete_session.execute(
                text("SELECT id FROM users WHERE id = :user_id"),
                {"user_id": user_id}
            )
            if not result.first():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )

            # 删除评分记录
            await delete_session.execute(
                text("DELETE FROM ratings WHERE user_id = :user_id"),
                {"user_id": user_id}
            )

            # 删除用户行为记录
            try:
                await delete_session.execute(
                    text("DELETE FROM user_histories WHERE user_id = :user_id"),
                    {"user_id": user_id}
                )
            except Exception as e:
                print(f"[DELETE USER] 删除用户行为记录时出错（可能表不存在）: {e}")

            # 删除推荐记录（忽略错误）
            try:
                await delete_session.execute(
                    text("DELETE FROM recommendations WHERE user_id = :user_id"),
                    {"user_id": user_id}
                )
            except Exception as e:
                print(f"[DELETE USER] 删除推荐记录时出错（可能表不存在）: {e}")

            # 删除用户
            await delete_session.execute(
                text("DELETE FROM users WHERE id = :user_id"),
                {"user_id": user_id}
            )

            await delete_session.commit()

        except Exception as e:
            await delete_session.rollback()
            raise e

    return {"message": "用户删除成功"}


# ==================== 电影管理 ====================

@router.get("/movies", response_model=dict)
async def get_movies_admin(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    title_cn: Optional[str] = Query(None, description="搜索中文标题"),
    title_en: Optional[str] = Query(None, description="搜索英文标题"),
    director: Optional[str] = Query(None, description="搜索导演"),
    release_year: Optional[int] = Query(None, description="搜索年份"),
    avg_rating: Optional[float] = Query(None, description="搜索评分（大于等于）"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员获取电影列表。
    """
    stmt = select(Movie)

    # 搜索条件
    if title_cn:
        stmt = stmt.where(Movie.title_cn.like(f"%{title_cn}%"))
    if title_en:
        stmt = stmt.where(Movie.title_en.like(f"%{title_en}%"))
    if director:
        stmt = stmt.where(Movie.director.like(f"%{director}%"))
    if release_year:
        stmt = stmt.where(Movie.release_year == release_year)
    if avg_rating is not None:
        stmt = stmt.where(Movie.avg_rating >= avg_rating)

    # 获取总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # 分页
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size).order_by(Movie.id.desc())

    # 执行查询
    result = await db.execute(stmt)
    movies = result.scalars().all()

    # 构建响应
    movie_responses = []
    for movie in movies:
        # 获取分类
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

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": movie_responses,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


@router.post("/movies", response_model=MovieResponse)
async def create_movie_admin(
    movie_data: MovieCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员创建新电影。
    """
    # 创建电影
    new_movie = Movie(
        title_cn=movie_data.title_cn,
        title_en=movie_data.title_en,
        poster_image=movie_data.poster_image,
        banner_image=movie_data.banner_image,
        director=movie_data.director,
        actors=movie_data.actors,
        description=movie_data.description,
        release_year=movie_data.release_year,
        avg_rating=movie_data.avg_rating or 0.0
    )

    db.add(new_movie)
    await db.commit()
    await db.refresh(new_movie)

    # 添加分类
    categories = movie_data.categories or []
    for cat_name in categories:
        category = Category(movie_id=new_movie.id, name=cat_name)
        db.add(category)

    await db.commit()

    return MovieResponse(
        id=new_movie.id,
        title_cn=new_movie.title_cn,
        title_en=new_movie.title_en,
        poster_image=new_movie.poster_image,
        banner_image=new_movie.banner_image,
        director=new_movie.director,
        actors=new_movie.actors,
        description=new_movie.description,
        release_year=new_movie.release_year,
        avg_rating=new_movie.avg_rating,
        categories=categories
    )


@router.put("/movies/{movie_id}")
async def update_movie_admin(
    movie_id: int,
    movie_data: MovieUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员更新电影信息。
    """
    # 查找电影
    stmt = select(Movie).where(Movie.id == movie_id)
    result = await db.execute(stmt)
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 更新字段
    update_data = movie_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field != "categories" and value is not None and hasattr(movie, field):
            setattr(movie, field, value)

    await db.commit()

    # 更新分类
    if update_data.get("categories") is not None:
        # 删除旧分类
        await db.execute(delete(Category).where(Category.movie_id == movie_id))

        # 添加新分类
        for cat_name in update_data["categories"]:
            category = Category(movie_id=movie_id, name=cat_name)
            db.add(category)

        await db.commit()

    return {"message": "电影更新成功"}


@router.delete("/movies/{movie_id}")
async def delete_movie_admin(
    movie_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员删除电影。
    """
    # 查找电影
    stmt = select(Movie).where(Movie.id == movie_id)
    result = await db.execute(stmt)
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 删除电影
    await db.delete(movie)
    await db.commit()

    return {"message": "电影删除成功"}


# ==================== 评论管理 ====================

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
    stmt = select(Rating)

    # 筛选条件
    if movie_name:
        stmt = stmt.join(Movie).where(
            or_(
                Movie.title_cn.like(f"%{movie_name}%"),
                Movie.title_en.like(f"%{movie_name}%")
            )
        )
    if username:
        stmt = stmt.join(User).where(User.username.like(f"%{username}%"))

    # 获取总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # 分页
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size).order_by(Rating.timestamp.desc())

    # 执行查询
    result = await db.execute(stmt)
    ratings = result.scalars().all()

    # 构建响应
    rating_responses = []
    for rating in ratings:
        # 获取用户名
        user_stmt = select(User).where(User.id == rating.user_id)
        user_result = await db.execute(user_stmt)
        user = user_result.scalar_one_or_none()

        # 获取电影标题
        movie_stmt = select(Movie).where(Movie.id == rating.movie_id)
        movie_result = await db.execute(movie_stmt)
        movie = movie_result.scalar_one_or_none()

        # 转换时间戳为 datetime
        created_at = None
        if rating.timestamp:
            created_at = datetime.fromtimestamp(rating.timestamp).isoformat()

        rating_responses.append({
            "id": rating.id,
            "user_id": rating.user_id,
            "username": user.username if user else "未知用户",
            "movie_id": rating.movie_id,
            "movie_title": movie.title_cn if movie else "未知电影",
            "rating": rating.rating,
            "created_at": created_at
        })

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": rating_responses,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


@router.delete("/ratings/{rating_id}")
async def delete_rating_admin(
    rating_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    管理员删除评论。
    """
    # 查找评论
    stmt = select(Rating).where(Rating.id == rating_id)
    result = await db.execute(stmt)
    rating = result.scalar_one_or_none()

    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )

    # 删除评论
    await db.delete(rating)
    await db.commit()

    return {"message": "评论删除成功"}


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
    stmt = select(Comment)

    # 筛选条件
    if movie_name:
        stmt = stmt.join(Movie).where(
            or_(
                Movie.title_cn.like(f"%{movie_name}%"),
                Movie.title_en.like(f"%{movie_name}%")
            )
        )
    if username:
        stmt = stmt.join(User).where(User.username.like(f"%{username}%"))

    # 获取总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # 分页
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size).order_by(Comment.create_time.desc())

    # 执行查询
    result = await db.execute(stmt)
    comments = result.scalars().all()

    # 构建响应
    comment_responses = []
    for comment in comments:
        # 获取用户名
        user_stmt = select(User).where(User.id == comment.user_id)
        user_result = await db.execute(user_stmt)
        user = user_result.scalar_one_or_none()

        # 获取电影标题
        movie_stmt = select(Movie).where(Movie.id == comment.movie_id)
        movie_result = await db.execute(movie_stmt)
        movie = movie_result.scalar_one_or_none()

        comment_responses.append({
            "id": comment.id,
            "user_id": comment.user_id,
            "username": user.username if user else "未知用户",
            "movie_id": comment.movie_id,
            "movie_title": movie.title_cn if movie else "未知电影",
            "content": comment.content,
            "create_time": comment.create_time.isoformat()
        })

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": comment_responses,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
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
    # 查找评论
    stmt = select(Comment).where(Comment.id == comment_id)
    result = await db.execute(stmt)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )

    # 删除评论
    await db.delete(comment)
    await db.commit()

    return {"message": "评论删除成功"}
