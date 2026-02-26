"""
推荐引擎。
加载 PyTorch 模型并生成个性化推荐。支持 SVD、NCF 和 Stacking 集成模型。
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

# 定义优化后的NCF模型 (必须与训练脚本一致)
class OptimizedNCF(nn.Module):
    def __init__(self, num_users, num_items, emb_size=16, mlp_layers=[64, 32, 16], dropout=0.5):
        super(OptimizedNCF, self).__init__()
        self.gmf_user_emb = nn.Embedding(num_users, emb_size)
        self.gmf_item_emb = nn.Embedding(num_items, emb_size)
        self.mlp_user_emb = nn.Embedding(num_users, emb_size)
        self.mlp_item_emb = nn.Embedding(num_items, emb_size)

        # 初始化嵌入层
        nn.init.xavier_uniform_(self.gmf_user_emb.weight)
        nn.init.xavier_uniform_(self.gmf_item_emb.weight)
        nn.init.xavier_uniform_(self.mlp_user_emb.weight)
        nn.init.xavier_uniform_(self.mlp_item_emb.weight)

        mlp_layers = [emb_size * 2] + mlp_layers
        self.mlp = nn.ModuleList()
        for i in range(len(mlp_layers) - 1):
            self.mlp.append(nn.Linear(mlp_layers[i], mlp_layers[i + 1]))
            self.mlp.append(nn.BatchNorm1d(mlp_layers[i + 1]))
            self.mlp.append(nn.ReLU())
            self.mlp.append(nn.Dropout(dropout))

        self.fusion = nn.Linear(emb_size + mlp_layers[-1], 1)
        nn.init.xavier_uniform_(self.fusion.weight)

        self.user_bias = nn.Embedding(num_users, 1)
        self.item_bias = nn.Embedding(num_items, 1)
        self.global_bias = nn.Parameter(torch.tensor([2.5]))

        # 初始化偏差
        nn.init.zeros_(self.user_bias.weight)
        nn.init.zeros_(self.item_bias.weight)

    def forward(self, user_idx, item_idx):
        # GMF部分
        gmf_user = self.gmf_user_emb(user_idx)
        gmf_item = self.gmf_item_emb(item_idx)
        gmf_output = gmf_user * gmf_item

        # MLP部分
        mlp_user = self.mlp_user_emb(user_idx)
        mlp_item = self.mlp_item_emb(item_idx)
        mlp_input = torch.cat([mlp_user, mlp_item], dim=1)

        mlp_output = mlp_input
        for layer in self.mlp:
            mlp_output = layer(mlp_output)

        # 融合GMF和MLP输出
        fusion_input = torch.cat([gmf_output, mlp_output], dim=1)
        fusion_output = self.fusion(fusion_input)

        # 添加偏差
        user_b = self.user_bias(user_idx).squeeze()
        item_b = self.item_bias(item_idx).squeeze()

        prediction = fusion_output.squeeze() + user_b + item_b + self.global_bias
        prediction = torch.clamp(prediction, 1.0, 5.0)

        return prediction

# 定义Stacking集成模型
class StackingEnsemble:
    def __init__(self):
        self.model = None
        self.feature_cols = None
        self._loaded = False

    async def load_model(self) -> None:
        """加载Stacking集成模型"""
        if self._loaded:
            return

        model_path = settings.stacking_ensemble_path
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Stacking集成模型文件未找到: {model_path}")

        try:
            import joblib
            self.model = joblib.load(model_path)
            self.feature_cols = self.model['feature_cols']
            self._loaded = True
            print("Stacking集成模型加载成功")
        except Exception as e:
            print(f"Stacking集成模型加载失败: {e}")
            raise

    def predict(self, X) -> List[float]:
        """
        使用Stacking集成模型进行预测

        Args:
            X: 特征数据，形状为 (n_samples, n_features)

        Returns:
            预测的评分列表，范围在 [1.0, 5.0] 之间
        """
        if not self._loaded:
            raise RuntimeError("Stacking集成模型未加载")

        # 确保特征列匹配
        if X.shape[1] != len(self.feature_cols):
            raise ValueError(f"特征数量不匹配，期望 {len(self.feature_cols)}, 实际 {X.shape[1]}")

        # 使用基模型进行预测
        xgb_pred = self.model['xgb_model'].predict(X)
        lgb_pred = self.model['lgb_model'].predict(X)
        cat_pred = self.model['cat_model'].predict(X)

        # 限制预测范围
        xgb_pred = self._clip_predictions(xgb_pred)
        lgb_pred = self._clip_predictions(lgb_pred)
        cat_pred = self._clip_predictions(cat_pred)

        # 生成元特征
        X_meta = self._create_meta_features(xgb_pred, lgb_pred, cat_pred)

        # 使用元学习器进行最终预测
        predictions = self.model['meta_learner'].predict(X_meta)
        predictions = self._clip_predictions(predictions)

        return predictions.tolist()

    def _create_meta_features(self, xgb_pred, lgb_pred, cat_pred) -> List[List[float]]:
        """创建元特征"""
        return [[xgb, lgb, cat] for xgb, lgb, cat in zip(xgb_pred, lgb_pred, cat_pred)]

    def _clip_predictions(self, predictions) -> List[float]:
        """限制预测范围在 [1.0, 5.0] 之间"""
        return [max(1.0, min(5.0, pred)) for pred in predictions]

class RecommendationEngine:
    """
    基于 PyTorch 的推荐引擎。支持 MatrixFactorization、OptimizedNCF 和 Stacking 集成模型。
    """

    def __init__(self, model_path: str, encoders_path: str, model_type: str = "matrix_factorization"):
        self.model_path = model_path
        self.encoders_path = encoders_path
        self.model_type = model_type  # "matrix_factorization" 或 "ncf" 或 "ncf_optimized" 或 "stacking"
        self.model = None
        self.user_encoder = None
        self.movie_encoder = None
        self._loaded = False
        self.device = torch.device("cpu") # 推理通常在 CPU 上进行

        # Stacking集成模型的特殊处理
        if model_type == "stacking":
            self.stacking_model = StackingEnsemble()

    async def initialize(self) -> None:
        """从磁盘加载模型和编码器。"""
        if not self._loaded:
            await self.reload_model()

    async def reload_model(self) -> None:
        """重新加载模型。"""
        if self.model_type == "stacking":
            await self.reload_stacking_model()
            return

        if not os.path.exists(self.model_path) or not os.path.exists(self.encoders_path):
            raise FileNotFoundError(f"模型文件未找到: {self.model_path} 或 {self.encoders_path}")

        print(f"正在加载推荐模型 from {self.model_path} (类型: {self.model_type})...")
        try:
            # 1. 加载编码器
            with open(self.encoders_path, 'rb') as f:
                encoders = pickle.load(f)
                self.user_encoder = encoders['user_encoder']
                self.movie_encoder = encoders['movie_encoder']

            # 2. 初始化模型结构
            n_users = len(self.user_encoder.classes_)
            n_items = len(self.movie_encoder.classes_)

            if self.model_type == "matrix_factorization":
                self.model = MatrixFactorization(n_users, n_items, emb_size=100)
            elif self.model_type == "ncf":
                # 原始NCF模型
                self.model = OptimizedNCF(n_users, n_items, emb_size=32, mlp_layers=[32, 16], dropout=0.3)
            elif self.model_type == "ncf_optimized":
                # 优化后的NCF模型
                self.model = OptimizedNCF(n_users, n_items, emb_size=16, mlp_layers=[64, 32, 16], dropout=0.5)
            else:
                raise ValueError(f"不支持的模型类型: {self.model_type}")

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

    async def reload_stacking_model(self) -> None:
        """重新加载Stacking集成模型。"""
        print(f"正在加载Stacking集成模型 from {self.model_path}...")
        try:
            await self.stacking_model.load_model()
            self._loaded = True
            print("Stacking集成模型加载成功")
        except Exception as e:
            print(f"Stacking集成模型加载失败: {e}")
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
                reason="热门推荐",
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
        # 1. 首先尝试从数据库推荐表中读取预计算的推荐结果
        from app.models.recommendation import Recommendation
        from sqlalchemy import select

        stmt = select(Recommendation, Movie).join(
            Movie, Recommendation.movie_id == Movie.id
        ).where(Recommendation.user_id == user_id).order_by(Recommendation.predicted_score.desc()).limit(n)

        result = await session.execute(stmt)
        rows = result.all()

        if rows:
            print(f"从数据库读取到用户 {user_id} 的 {len(rows)} 条推荐结果")
            recommendations = []
            for rec, movie in rows:
                recommendations.append(RecommendationResponse(
                    movie_id=movie.id,
                    title_cn=movie.title_cn,
                    title_en=movie.title_en,
                    poster_image=movie.poster_image,
                    banner_image=movie.banner_image,
                    predicted_score=rec.predicted_score,
                    reason=rec.reason or "每日推荐",
                    avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                    description=movie.description,
                    release_year=movie.release_year,
                ))
            return recommendations

        print(f"数据库中未找到用户 {user_id} 的推荐结果，返回热门推荐")

        # 直接返回热门推荐，不提供实时推荐
        return await self.get_popular_movies(session, n)
        top_n = scored_candidates[:n]

        # 9. 构造响应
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

# 配置NCF模型路径
ncf_encoders_path = os.path.join(os.path.dirname(settings.ncf_model_path), "ncf_encoders.pkl")
ncf_recommendation_engine = RecommendationEngine(settings.ncf_model_path, ncf_encoders_path, model_type="ncf")

# 配置优化后的NCF模型路径
ncf_optimized_encoders_path = os.path.join(os.path.dirname(settings.ncf_model_optimized_path), "ncf_encoders_optimized.pkl")
ncf_optimized_recommendation_engine = RecommendationEngine(settings.ncf_model_optimized_path, ncf_optimized_encoders_path, model_type="ncf_optimized")

# 配置Stacking集成模型路径（效果最好的模型）
stacking_recommendation_engine = RecommendationEngine(
    settings.stacking_ensemble_path,
    encoders_path,  # stacking模型不需要单独的编码器，使用与SVD相同的
    model_type="stacking"
)
