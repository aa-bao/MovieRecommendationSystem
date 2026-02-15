"""
推荐引擎。
加载 PyTorch SVD 模型并生成个性化推荐。
"""
import os
import pickle
import torch
import torch.nn as nn
from typing import List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.movie import Movie
from app.models.rating import Rating
from app.schemas.recommendation import RecommendationResponse

# 定义矩阵分解模型 (必须与训练脚本一致)
class MatrixFactorization(nn.Module):
    def __init__(self, num_users, num_items, emb_size=100):
        super(MatrixFactorization, self).__init__()
        self.user_emb = nn.Embedding(num_users, emb_size)
        self.item_emb = nn.Embedding(num_items, emb_size)
        
        # 偏置项 (Bias terms)
        self.user_bias = nn.Embedding(num_users, 1)
        self.item_bias = nn.Embedding(num_items, 1)
        
        # 初始化权重 (有助于收敛)
        self.user_emb.weight.data.uniform_(0, 0.05)
        self.item_emb.weight.data.uniform_(0, 0.05)
        self.user_bias.weight.data.uniform_(-0.01, 0.01)
        self.item_bias.weight.data.uniform_(-0.01, 0.01)
        
    def forward(self, u, v):
        U = self.user_emb(u)
        V = self.item_emb(v)
        
        b_u = self.user_bias(u).squeeze()
        b_v = self.item_bias(v).squeeze()
        
        # 预测评分 = 用户向量 * 电影向量 + 用户偏置 + 电影偏置
        return (U * V).sum(1) + b_u + b_v

class RecommendationEngine:
    """
    基于 PyTorch MatrixFactorization 的推荐引擎。
    """

    def __init__(self, model_path: str, encoders_path: str):
        self.model_path = model_path
        self.encoders_path = encoders_path
        self.model = None
        self.user_encoder = None
        self.movie_encoder = None
        self._loaded = False
        self.device = torch.device("cpu") # 推理通常在 CPU 上进行

    async def initialize(self) -> None:
        """从磁盘加载模型和编码器。"""
        if not self._loaded:
            await self.reload_model()

    async def reload_model(self) -> None:
        """重新加载模型。"""
        if not os.path.exists(self.model_path) or not os.path.exists(self.encoders_path):
            print(f"警告: 模型文件未找到 ({self.model_path} 或 {self.encoders_path})")
            # 尝试使用绝对路径查找 (如果相对路径失败)
            abs_model_path = os.path.abspath(self.model_path)
            abs_encoders_path = os.path.abspath(self.encoders_path)
            print(f"尝试绝对路径: {abs_model_path}")
            
            if os.path.exists(abs_model_path) and os.path.exists(abs_encoders_path):
                 self.model_path = abs_model_path
                 self.encoders_path = abs_encoders_path
            else:
                self._loaded = True # 标记为已尝试加载
                return

        print(f"正在加载推荐模型 from {self.model_path}...")
        try:
            # 1. 加载编码器
            with open(self.encoders_path, 'rb') as f:
                encoders = pickle.load(f)
                self.user_encoder = encoders['user_encoder']
                self.movie_encoder = encoders['movie_encoder']
            
            # 2. 初始化模型结构
            n_users = len(self.user_encoder.classes_)
            n_items = len(self.movie_encoder.classes_)
            
            self.model = MatrixFactorization(n_users, n_items, emb_size=100)
            
            # 3. 加载模型权重
            state_dict = torch.load(self.model_path, map_location=self.device, weights_only=True)
            self.model.load_state_dict(state_dict)
            self.model.to(self.device)
            self.model.eval() # 设置为评估模式
            
            self._loaded = True
            print("推荐模型加载成功")
        except Exception as e:
            print(f"模型加载失败: {e}")
            import traceback
            traceback.print_exc()
            self._loaded = True

    async def get_popular_movies(
        self,
        session: AsyncSession,
        limit: int = 10,
    ) -> List[RecommendationResponse]:
        """获取热门电影 (冷启动 fallback)。"""
        from sqlalchemy import func
        stmt = select(Movie).order_by(func.json_extract(Movie.rating, "$.average_rating").desc()).limit(limit)
        result = await session.execute(stmt)
        movies = result.scalars().all()

        recommendations = []
        for movie in movies:
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=None,
                reason="基于全局评分的热门电影",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)
        return recommendations

    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: int,
        n: int = 10,
    ) -> List[RecommendationResponse]:
        """为用户生成个性化推荐。"""
        # 1. 如果模型未加载，回退到热门
        if self.model is None or self.user_encoder is None:
            return await self.get_popular_movies(session, n)

        # 2. 检查用户是否在编码器中 (是否是老用户)
        str_user_id = str(user_id)
        
        # 检查是否在 classes_ 中
        # 注意: LabelEncoder 的 classes_ 包含所有已知标签
        # 使用 transform 可能会抛出错误，所以先检查
        if str_user_id not in self.user_encoder.classes_:
            print(f"用户 {user_id} 未在训练集中，使用热门推荐")
            return await self.get_popular_movies(session, n)
            
        try:
            user_idx = self.user_encoder.transform([str_user_id])[0]
        except ValueError:
            # 双重保险
            return await self.get_popular_movies(session, n)

        # 3. 获取用户已看过的电影 (避免推荐已看)
        stmt = select(Rating.movie_id).where(Rating.user_id == user_id)
        result = await session.execute(stmt)
        watched_movie_ids = set(row[0] for row in result.all())

        # 4. 获取所有电影候选集
        stmt = select(Movie)
        result = await session.execute(stmt)
        all_movies = result.scalars().all()
        
        # 5. 准备预测数据
        candidate_movies = []
        candidate_movie_indices = []
        
        # 优化: 预先获取 movie classes set 以加速查找
        known_movie_ids = set(self.movie_encoder.classes_)
        
        for movie in all_movies:
            if movie.id in watched_movie_ids:
                continue
            
            str_movie_id = str(movie.id)
            if str_movie_id in known_movie_ids:
                try:
                    movie_idx = self.movie_encoder.transform([str_movie_id])[0]
                    candidate_movies.append(movie)
                    candidate_movie_indices.append(movie_idx)
                except ValueError:
                    continue
        
        if not candidate_movies:
            return await self.get_popular_movies(session, n)
            
        # 6. 批量预测
        # 将 user_idx 扩展到与 candidates 相同的长度
        user_tensor = torch.tensor([user_idx] * len(candidate_movies), dtype=torch.long).to(self.device)
        movie_tensor = torch.tensor(candidate_movie_indices, dtype=torch.long).to(self.device)
        
        with torch.no_grad():
            predictions = self.model(user_tensor, movie_tensor)
            
        # 7. 排序并取 Top N
        scored_candidates = []
        for i, score in enumerate(predictions):
            scored_candidates.append((score.item(), candidate_movies[i]))
            
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        top_n = scored_candidates[:n]
        
        # 8. 构造响应
        recommendations = []
        for score, movie in top_n:
            final_score = max(1.0, min(5.0, score))
            
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=round(final_score, 2),
                reason="基于您的观看历史",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)
            
        return recommendations

    async def get_recommendations_from_cache(
        self,
        session: AsyncSession,
        user_id: int,
        n: int = 10,
    ) -> List[RecommendationResponse]:
        """从缓存表获取推荐"""
        from datetime import date
        from app.models.daily_recommendation import DailyRecommendation
        from sqlalchemy import select

        # 获取最新的推荐
        stmt = (
            select(DailyRecommendation, Movie)
            .join(Movie, DailyRecommendation.movie_id == Movie.id)
            .where(DailyRecommendation.user_id == user_id)
            .where(DailyRecommendation.rank <= n)
            .order_by(DailyRecommendation.rank)
        )
        result = await session.execute(stmt)
        rows = result.all()

        if not rows:
            # 缓存为空，返回 None 让调用方处理回退
            return []

        recommendations = []
        for daily_rec, movie in rows:
            rec = RecommendationResponse(
                movie_id=movie.id,
                title_cn=movie.title_cn,
                title_en=movie.title_en,
                poster_image=movie.poster_image,
                banner_image=movie.banner_image,
                predicted_score=daily_rec.predicted_score,
                reason=f"基于 {daily_rec.recommendation_date} 的智能推荐",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
            )
            recommendations.append(rec)

        return recommendations

# 配置路径
encoders_path = os.path.join(os.path.dirname(settings.svd_model_path), "encoders.pkl")
recommendation_engine = RecommendationEngine(settings.svd_model_path, encoders_path)
