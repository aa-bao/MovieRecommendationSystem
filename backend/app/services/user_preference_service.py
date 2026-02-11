"""
用户偏好分析服务层。

分析用户的历史行为数据，挖掘用户偏好特征。
"""
from typing import Dict, List, Any, Optional
from collections import Counter
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user_history import UserHistory
from app.models.rating import Rating
from app.models.movie import Movie


class UserPreferenceService:
    """用户偏好分析业务逻辑服务。"""

    async def analyze_user_history(
        self,
        db: AsyncSession,
        *,
        user_id: int
    ) -> Dict[str, Any]:
        """
        分析用户历史行为数据。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            包含用户历史行为统计的字典
        """
        # 获取评分历史
        rating_stmt = select(Rating).where(Rating.user_id == user_id)
        rating_result = await db.execute(rating_stmt)
        ratings = rating_result.scalars().all()

        # 获取行为历史
        behavior_stmt = select(UserHistory).where(
            UserHistory.user_id == user_id
        ).order_by(UserHistory.create_time.desc())
        behavior_result = await db.execute(behavior_stmt)
        behaviors = behavior_result.scalars().all()

        # 统计各类行为数量
        behavior_counts = {}
        for b in behaviors:
            btype = b.behavior_type.value if hasattr(b.behavior_type, 'value') else str(b.behavior_type)
            behavior_counts[btype] = behavior_counts.get(btype, 0) + 1

        return {
            "user_id": user_id,
            "total_ratings": len(ratings),
            "total_behaviors": len(behaviors),
            "behavior_counts": behavior_counts,
            "avg_rating": float(sum(r.rating for r in ratings) / len(ratings)) if ratings else 0,
            "recent_activities": [
                {
                    "behavior_type": b.behavior_type,
                    "movie_id": b.movie_id,
                    "create_time": b.create_time
                }
                for b in behaviors[:10]  # 最近10条
            ]
        }

    async def get_favorite_genres(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        获取用户偏好的电影类型。

        基于用户评分较高的电影的类型分布。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            top_n: 返回前 N 个偏好类型

        Returns:
            按偏好程度排序的类型列表
        """
        # 获取用户评分较高的电影（4分以上）
        from sqlalchemy.orm import selectinload

        stmt = (
            select(Rating, Movie)
            .join(Movie, Rating.movie_id == Movie.id)
            .options(selectinload(Movie.categories))
            .where(
                and_(
                    Rating.user_id == user_id,
                    Rating.rating >= 4.0
                )
            )
        )
        result = await db.execute(stmt)
        rows = result.all()

        if not rows:
            return []

        # 统计类型出现次数
        genre_counter = Counter()
        for rating, movie in rows:
            if movie.categories:
                for category in movie.categories:
                    genre_counter[category.name] += 1

        # 转换为结果列表
        favorite_genres = [
            {
                "genre": genre,
                "count": count,
                "percentage": round(count / len(rows) * 100, 2)
            }
            for genre, count in genre_counter.most_common(top_n)
        ]

        return favorite_genres

    async def get_favorite_actors(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        获取用户偏好的演员。

        基于用户观看/收藏/评分高的电影中演员的出现频率。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            top_n: 返回前 N 个偏好演员

        Returns:
            按偏好程度排序的演员列表
        """
        # 获取用户互动过的电影（观看、收藏、评分）
        stmt = select(Movie).join(
            UserHistory, UserHistory.movie_id == Movie.id
        ).where(
            UserHistory.user_id == user_id
        ).distinct()
        result = await db.execute(stmt)
        movies = result.scalars().all()

        if not movies:
            return []

        # 统计演员出现次数
        actor_counter = Counter()
        for movie in movies:
            if movie.actors:
                # 演员字段可能是逗号分隔的字符串
                actors_list = [a.strip() for a in movie.actors.split(',') if a.strip()]
                for actor in actors_list:
                    actor_counter[actor] += 1

        # 转换为结果列表
        favorite_actors = [
            {
                "actor": actor,
                "count": count,
                "movie_count": count  # 出现在多少部电影中
            }
            for actor, count in actor_counter.most_common(top_n)
        ]

        return favorite_actors

    async def get_preference_profile(
        self,
        db: AsyncSession,
        *,
        user_id: int
    ) -> Dict[str, Any]:
        """
        生成用户偏好画像。

        综合分析用户的各种偏好特征。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            包含用户偏好画像的字典
        """
        # 并行获取各类偏好数据
        history_analysis = await self.analyze_user_history(db, user_id=user_id)
        favorite_genres = await self.get_favorite_genres(db, user_id=user_id)
        favorite_actors = await self.get_favorite_actors(db, user_id=user_id)

        # 获取用户的平均评分
        avg_rating = history_analysis.get("avg_rating", 0)

        # 判断用户类型
        user_type = "inactive"
        if history_analysis["total_behaviors"] > 50:
            user_type = "active"
        elif history_analysis["total_behaviors"] > 10:
            user_type = "moderate"

        return {
            "user_id": user_id,
            "user_type": user_type,
            "engagement_level": {
                "total_ratings": history_analysis["total_ratings"],
                "total_behaviors": history_analysis["total_behaviors"],
                "avg_rating": avg_rating
            },
            "favorite_genres": favorite_genres,
            "favorite_actors": favorite_actors,
            "behavior_summary": history_analysis["behavior_counts"]
        }


# 单例实例
user_preference_service = UserPreferenceService()
