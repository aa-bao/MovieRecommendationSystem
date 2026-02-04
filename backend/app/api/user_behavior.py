"""
用户行为追踪 API 路由。
处理用户点击、浏览、观看、收藏等行为记录。
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, and_
from sqlalchemy.orm import selectinload

from app.dependencies import get_db, get_current_user
from app.schemas.user_history import UserHistoryCreate, UserHistoryResponse, UserHistoryListResponse
from app.models.user_history import UserHistory
from app.models.user import User


router = APIRouter()


@router.get("/status", response_model=dict)
async def get_user_interaction_status(
    movie_id: int = Query(..., description="电影 ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户对指定电影的交互状态（是否收藏、是否已看）。
    """
    # 检查是否收藏
    collect_stmt = select(UserHistory).where(
        and_(
            UserHistory.user_id == current_user.id,
            UserHistory.movie_id == movie_id,
            UserHistory.behavior_type == 'collect'
        )
    )
    collect_result = await db.execute(collect_stmt)
    is_collected = collect_result.scalar_one_or_none() is not None

    # 检查是否已看
    watch_stmt = select(UserHistory).where(
        and_(
            UserHistory.user_id == current_user.id,
            UserHistory.movie_id == movie_id,
            UserHistory.behavior_type == 'watch'
        )
    )
    watch_result = await db.execute(watch_stmt)
    is_watched = watch_result.scalar_one_or_none() is not None

    return {
        "is_collected": is_collected,
        "is_watched": is_watched
    }

@router.post("/", response_model=UserHistoryResponse, status_code=status.HTTP_201_CREATED)
async def record_behavior(
    behavior_data: UserHistoryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    记录用户行为。

    需要认证。
    支持的行为类型：
    - **click**: 点击
    - **browse**: 浏览
    - **watch**: 观看
    - **collect**: 收藏

    - **movie_id**: 电影 ID
    - **behavior_type**: 行为类型
    """
    # 检查电影是否存在
    from app.models.movie import Movie
    movie_stmt = select(Movie).where(Movie.id == behavior_data.movie_id)
    movie_result = await db.execute(movie_stmt)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="电影不存在"
        )

    # 针对 browse (浏览) 和 click (点击) 行为，我们应该避免短时间内重复记录
    # 尤其是当前端页面加载时自动触发的 browse
    if behavior_data.behavior_type in ['browse', 'click']:
        # 检查最近 1 分钟内是否已有相同记录
        from datetime import datetime, timedelta
        one_minute_ago = datetime.utcnow() - timedelta(minutes=1)
        
        check_stmt = select(UserHistory).where(
            and_(
                UserHistory.user_id == current_user.id,
                UserHistory.movie_id == behavior_data.movie_id,
                UserHistory.behavior_type == behavior_data.behavior_type,
                UserHistory.create_time > one_minute_ago
            )
        )
        check_result = await db.execute(check_stmt)
        existing = check_result.scalar_one_or_none()
        
        if existing:
            # 如果已有近期记录，直接返回该记录，不创建新的
            return {
                "id": existing.id,
                "user_id": existing.user_id,
                "movie_id": existing.movie_id,
                "behavior_type": existing.behavior_type,
                "create_time": existing.create_time,
                "movie": None
            }
    
    # 对于其他类型的行为（如 watch, collect），可以考虑是否也需要去重
    # 例如，如果用户多次点击收藏，只记录一条
    if behavior_data.behavior_type in ['watch', 'collect']:
         check_stmt = select(UserHistory).where(
            and_(
                UserHistory.user_id == current_user.id,
                UserHistory.movie_id == behavior_data.movie_id,
                UserHistory.behavior_type == behavior_data.behavior_type
            )
        )
         check_result = await db.execute(check_stmt)
         existing = check_result.scalar_one_or_none()
         if existing:
             return {
                "id": existing.id,
                "user_id": existing.user_id,
                "movie_id": existing.movie_id,
                "behavior_type": existing.behavior_type,
                "create_time": existing.create_time,
                "movie": None
            }

    # 创建行为记录
    new_behavior = UserHistory(
        user_id=current_user.id,
        movie_id=behavior_data.movie_id,
        behavior_type=behavior_data.behavior_type
    )

    db.add(new_behavior)
    await db.commit()
    await db.refresh(new_behavior)

    return {
        "id": new_behavior.id,
        "user_id": new_behavior.user_id,
        "movie_id": new_behavior.movie_id,
        "behavior_type": new_behavior.behavior_type,
        "create_time": new_behavior.create_time,
        "movie": None
    }


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_behavior(
    movie_id: int = Query(..., description="电影 ID"),
    behavior_type: str = Query(..., description="行为类型"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除用户行为（例如取消收藏）。

    需要认证。
    """
    # 查找行为记录
    stmt = select(UserHistory).where(
        and_(
            UserHistory.user_id == current_user.id,
            UserHistory.movie_id == movie_id,
            UserHistory.behavior_type == behavior_type
        )
    )
    result = await db.execute(stmt)
    behavior = result.scalar_one_or_none()

    if not behavior:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行为记录不存在"
        )

    await db.delete(behavior)
    await db.commit()

@router.get("/", response_model=UserHistoryListResponse)
async def get_user_behaviors(
    behavior_type: Optional[str] = Query(None, description="筛选行为类型"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户的行为历史。

    需要认证。
    - **behavior_type**: 筛选特定行为类型（可选）
    - **page**: 页码
    - **page_size**: 每页数量
    """
    # 构建基础查询
    stmt = select(UserHistory).where(UserHistory.user_id == current_user.id)

    if behavior_type:
        stmt = stmt.where(UserHistory.behavior_type == behavior_type)

    # 计算总数
    # 使用 select(func.count()) 替代 count_stmt
    # 修复：直接计算符合条件的行数，避免子查询带来的问题
    count_stmt = select(func.count()).where(UserHistory.user_id == current_user.id)
    if behavior_type:
        count_stmt = count_stmt.where(UserHistory.behavior_type == behavior_type)
        
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    # 分页查询
    # Import Movie model to avoid UnboundLocalError
    from app.models.movie import Movie
    
    stmt = stmt.order_by(desc(UserHistory.create_time)).offset((page - 1) * page_size).limit(page_size)
    # 修复：Movie.categories 是一个关系，需要正确加载
    # 由于 UserHistory.movie 是一个对象，我们需要先加载它，然后再加载它的 categories
    stmt = stmt.options(selectinload(UserHistory.movie).selectinload(Movie.categories))

    result = await db.execute(stmt)
    behaviors = result.scalars().all()
    
    # 显式转换为字典，避免 Pydantic 直接验证 ORM 对象时可能出现的问题
    items = []
    for b in behaviors:
        # 获取关联的电影数据
        movie_data = None
        if b.movie:
            # 手动构建 categories 列表
            categories = [c.name for c in b.movie.categories] if b.movie.categories else []
            
            movie_data = {
                "id": b.movie.id,
                "title_cn": b.movie.title_cn,
                "title_en": b.movie.title_en,
                "poster_image": b.movie.poster_image,
                "banner_image": b.movie.banner_image,
                "director": b.movie.director,
                "actors": b.movie.actors,
                "description": b.movie.description,
                "release_year": b.movie.release_year,
                "avg_rating": b.movie.avg_rating,
                "categories": categories
            }

        items.append({
            "id": b.id,
            "user_id": b.user_id,
            "movie_id": b.movie_id,
            "behavior_type": b.behavior_type,
            "create_time": b.create_time,
            "movie": movie_data
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/stats")
async def get_behavior_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户行为统计。

    需要认证。
    返回各类行为的数量统计。
    """
    from sqlalchemy import func

    stmt = select(
        UserHistory.behavior_type,
        func.count(UserHistory.id)
    ).where(
        UserHistory.user_id == current_user.id
    ).group_by(UserHistory.behavior_type)

    result = await db.execute(stmt)
    # 确保键是字符串，以便 JSON 序列化
    # 数据库返回的可能是 Enum 对象或字符串，这里统一处理
    stats = {}
    for row in result.all():
        behavior_type = row[0]
        # 如果是枚举类型，获取其 value
        if hasattr(behavior_type, 'value'):
            key = behavior_type.value
        else:
            key = str(behavior_type)
        stats[key] = row[1]

    return {
        "user_id": current_user.id,
        "total_clicks": stats.get("click", 0),
        "total_browses": stats.get("browse", 0),
        "total_watches": stats.get("watch", 0),
        "total_collects": stats.get("collect", 0),
        "total": sum(stats.values())
    }
