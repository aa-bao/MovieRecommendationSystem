"""
基于内容的推荐算法。

通过分析用户喜欢电影的类型、导演、演员等特征，推荐相似电影。
"""
from typing import List, Dict, Set, Optional
from collections import Counter
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.models.rating import Rating
from app.models.user_history import UserHistory


class ContentBasedRecommender:
    """
    基于内容的推荐器。

    推荐策略：
    1. 分析用户高评分电影（>=4分）的特征
    2. 提取偏好特征（类型、导演、演员）
    3. 匹配具有相似特征的未观看电影
    4. 按特征匹配度排序
    """

    async def get_user_liked_features(
        self,
        db: AsyncSession,
        user_id: int
    ) -> Dict[str, Counter]:
        """
        获取用户喜欢电影的特征统计。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            包含类型、导演、演员计数器的字典
        """
        # 获取用户评分 >= 4 的电影（预加载类型信息）
        from sqlalchemy.orm import selectinload
        from app.models.category import Category

        stmt = (
            select(Movie)
            .join(Rating, Rating.movie_id == Movie.id)
            .options(selectinload(Movie.categories))
            .where(
                and_(
                    Rating.user_id == user_id,
                    Rating.rating >= 4.0
                )
            )
        )
        result = await db.execute(stmt)
        liked_movies = result.scalars().all()

        if not liked_movies:
            return {"genres": Counter(), "directors": Counter(), "actors": Counter()}

        # 统计特征
        genre_counter = Counter()
        director_counter = Counter()
        actor_counter = Counter()

        for movie in liked_movies:
            # 类型统计
            if movie.categories:
                for category in movie.categories:
                    genre_counter[category.name] += 1

            # 导演统计
            if movie.director:
                director_counter[movie.director] += 1

            # 演员统计
            if movie.actors:
                actors_list = [a.strip() for a in movie.actors.split(',') if a.strip()]
                for actor in actors_list:
                    actor_counter[actor] += 1

        return {
            "genres": genre_counter,
            "directors": director_counter,
            "actors": actor_counter
        }

    async def get_user_watched_movie_ids(
        self,
        db: AsyncSession,
        user_id: int
    ) -> Set[int]:
        """
        获取用户已观看/评分的电影ID集合。

        Args:
            db: 数据库会话
            user_id: 用户 ID

        Returns:
            已观看电影ID集合
        """
        # 从评分表获取
        rating_stmt = select(Rating.movie_id).where(Rating.user_id == user_id)
        rating_result = await db.execute(rating_stmt)
        watched_ids = {row[0] for row in rating_result.all()}

        # 从行为表获取（观看、收藏）
        behavior_stmt = select(UserHistory.movie_id).where(
            and_(
                UserHistory.user_id == user_id,
                UserHistory.behavior_type.in_(['watch', 'collect'])
            )
        )
        behavior_result = await db.execute(behavior_stmt)
        watched_ids.update(row[0] for row in behavior_result.all())

        return watched_ids

    def calculate_movie_score(
        self,
        movie: Movie,
        user_features: Dict[str, Counter],
        genre_weight: float = 2.0,
        director_weight: float = 1.5,
        actor_weight: float = 1.0
    ) -> float:
        """
        计算电影与用户偏好的匹配分数。

        Args:
            movie: 电影对象
            user_features: 用户特征统计
            genre_weight: 类型权重
            director_weight: 导演权重
            actor_weight: 演员权重

        Returns:
            匹配分数（越高越匹配）
        """
        score = 0.0

        # 类型匹配
        if movie.categories and user_features["genres"]:
            for category in movie.categories:
                if category.name in user_features["genres"]:
                    score += user_features["genres"][category.name] * genre_weight

        # 导演匹配
        if movie.director and user_features["directors"]:
            if movie.director in user_features["directors"]:
                score += user_features["directors"][movie.director] * director_weight

        # 演员匹配
        if movie.actors and user_features["actors"]:
            actors_list = [a.strip() for a in movie.actors.split(',') if a.strip()]
            for actor in actors_list:
                if actor in user_features["actors"]:
                    score += user_features["actors"][actor] * actor_weight

        return score

    async def recommend(
        self,
        db: AsyncSession,
        user_id: int,
        n: int = 10,
        min_avg_rating: float = 6.0
    ) -> List[Movie]:
        """
        为用户生成基于内容的推荐。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            n: 推荐数量
            min_avg_rating: 最低平均评分过滤

        Returns:
            推荐电影列表（按匹配度排序）
        """
        from sqlalchemy.orm import selectinload

        # 获取用户偏好特征
        user_features = await self.get_user_liked_features(db, user_id)

        # 如果没有任何偏好数据，返回空列表
        if not any(user_features.values()):
            return []

        # 获取已观看电影ID
        watched_ids = await self.get_user_watched_movie_ids(db, user_id)

        # 获取候选电影（过滤已观看 + 评分过滤，预加载类型信息）
        stmt = (
            select(Movie)
            .options(selectinload(Movie.categories))
            .where(
                and_(
                    ~Movie.id.in_(watched_ids) if watched_ids else True,
                    func.json_extract(Movie.rating, "$.average_rating") >= min_avg_rating
                )
            )
        )
        result = await db.execute(stmt)
        candidate_movies = result.scalars().all()

        if not candidate_movies:
            return []

        # 为每部电影计算匹配分数
        scored_movies = []
        for movie in candidate_movies:
            score = self.calculate_movie_score(movie, user_features)
            if score > 0:  # 只保留有匹配的
                scored_movies.append((movie, score))

        # 按分数降序排序
        scored_movies.sort(key=lambda x: x[1], reverse=True)

        # 返回前 N 部电影
        return [movie for movie, _ in scored_movies[:n]]


# 单例实例
content_based_recommender = ContentBasedRecommender()
