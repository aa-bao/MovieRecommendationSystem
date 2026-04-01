"""
离线推荐服务

使用最优模型批量生成推荐
"""
import os
import pickle
import joblib
import asyncio
import numpy as np
import torch
from datetime import date
from typing import List, Dict, Optional
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.models.user import User
from app.models.movie import Movie
from app.models.rating import Rating
from app.core.recommendation import MatrixFactorization


class OfflineRecommendationService:
    """离线推荐生成服务"""

    def __init__(
        self,
        model_dir: Optional[str] = None,
        stacking_model_name: str = "stacking_ensemble_pre.pkl",
        feature_columns_name: str = "feature_columns_enhanced.pkl",
        torch_model_name: str = "SVD_model_pytorch.pth",
        encoders_name: str = "encoders.pkl",
    ):
        """
        初始化离线推荐服务

        Args:
            model_dir: 模型文件目录，默认为 app/models/ml/
            stacking_model_name: Stacking模型文件名
            feature_columns_name: 特征列文件名
            torch_model_name: Torch模型文件名
            encoders_name: 编码器文件名
        """
        if model_dir is None:
            # 默认使用 app/models/ml/ 目录
            current_dir = Path(__file__).parent.parent.parent
            model_dir = current_dir / "models" / "ml"

        self.model_dir = Path(model_dir)

        # 设置模型路径
        self.stacking_model_path = str(self.model_dir / "stacking" / stacking_model_name)
        self.feature_columns_path = str(self.model_dir / "stacking" / feature_columns_name)
        self.torch_model_path = str(self.model_dir / "torch" / torch_model_name)
        self.encoders_path = str(self.model_dir / "torch" / encoders_name)

        # 模型实例
        self.stacking_model = None
        self.xgb_model = None
        self.lgb_model = None
        self.cat_model = None
        self.feature_columns = None
        self.torch_model = None
        self.user_encoder = None
        self.movie_encoder = None
        self.device = torch.device("cpu")

        # 模型是否已加载
        self.models_loaded = False

    def load_models(self):
        """加载所有需要的模型"""
        print("开始加载模型...")

        # 验证模型文件是否存在
        for path, name in [
            (self.stacking_model_path, "Stacking Ensemble"),
            (self.feature_columns_path, "特征列"),
            (self.torch_model_path, "Torch SVD"),
            (self.encoders_path, "编码器")
        ]:
            if not os.path.exists(path):
                raise FileNotFoundError(f"找不到{name}模型文件: {path}")

        # 加载 Stacking Ensemble 模型（使用 joblib）
        with open(self.stacking_model_path, 'rb') as f:
            ensemble_dict = joblib.load(f)

        self.stacking_model = ensemble_dict['meta_learner']
        self.xgb_model = ensemble_dict['xgb_model']
        self.lgb_model = ensemble_dict['lgb_model']
        self.cat_model = ensemble_dict['cat_model']
        self.feature_columns = ensemble_dict['feature_cols']

        print(f"✓ Stacking Ensemble 模型加载成功")
        print(f"  - Meta learner: {type(self.stacking_model).__name__}")
        print(f"  - XGBoost: {type(self.xgb_model).__name__}")
        print(f"  - LightGBM: {type(self.lgb_model).__name__}")
        print(f"  - CatBoost: {type(self.cat_model).__name__}")
        print(f"✓ 特征列加载成功: {len(self.feature_columns)} 个特征")

        # 加载编码器
        with open(self.encoders_path, 'rb') as f:
            encoders = pickle.load(f)
            self.user_encoder = encoders['user_encoder']
            self.movie_encoder = encoders['movie_encoder']

        # 加载 Torch 模型
        n_users = len(self.user_encoder.classes_)
        n_items = len(self.movie_encoder.classes_)
        self.torch_model = MatrixFactorization(n_users, n_items, emb_size=100)
        state_dict = torch.load(self.torch_model_path, map_location=self.device, weights_only=False)
        self.torch_model.load_state_dict(state_dict)
        self.torch_model.to(self.device)
        self.torch_model.eval()
        print(f"✓ Torch SVD 模型加载成功")

        print("所有模型加载完成！\n")
        self.models_loaded = True

    def extract_cf_features(self, user_id: int, movie_ids: List[int]) -> tuple:
        """提取 CF 嵌入特征"""
        str_user_id = str(user_id)
        str_movie_ids = [str(mid) for mid in movie_ids]

        if str_user_id not in self.user_encoder.classes_:
            return None, []

        try:
            user_idx = self.user_encoder.transform([str_user_id])[0]
            movie_indices = []
            valid_movie_ids = []

            for str_mid, mid in zip(str_movie_ids, movie_ids):
                if str_mid in self.movie_encoder.classes_:
                    movie_indices.append(self.movie_encoder.transform([str_mid])[0])
                    valid_movie_ids.append(mid)

            if not movie_indices:
                return None, []

            # 批量获取嵌入
            user_tensor = torch.tensor([user_idx] * len(movie_indices), dtype=torch.long).to(self.device)
            movie_tensor = torch.tensor(movie_indices, dtype=torch.long).to(self.device)

            with torch.no_grad():
                user_emb = self.torch_model.user_emb(user_tensor).cpu().numpy()
                movie_emb = self.torch_model.item_emb(movie_tensor).cpu().numpy()

            # 合并用户和电影嵌入
            cf_features = np.concatenate([user_emb, movie_emb], axis=1)
            return cf_features, valid_movie_ids

        except Exception as e:
            print(f"提取 CF 特征出错: {e}")
            return None, []

    def build_features(
        self,
        user_id: int,
        movie_id: int,
        user_stats: Dict,
        movie_stats: Dict,
        cf_features: np.ndarray = None,
    ) -> np.ndarray:
        """构建特征向量"""
        features = {}

        # 基础特征
        features['user_id'] = user_id
        features['movie_id'] = movie_id

        # 用户统计特征
        features['user_avg_rating'] = user_stats.get('avg_rating', 0)
        features['user_rating_count'] = user_stats.get('rating_count', 0)
        features['user_rating_std'] = user_stats.get('rating_std', 0)
        features['user_min_rating'] = user_stats.get('min_rating', 1)
        features['user_max_rating'] = user_stats.get('max_rating', 5)

        # 电影统计特征
        features['movie_avg_rating'] = movie_stats.get('avg_rating', 0)
        features['movie_rating_count'] = movie_stats.get('rating_count', 0)

        # CF 嵌入特征
        if cf_features is not None:
            for i, val in enumerate(cf_features.flatten()):
                features[f'cf_emb_{i}'] = val

        # 构建特征向量
        feature_vector = []
        for col in self.feature_columns:
            feature_vector.append(features.get(col, 0))

        return np.array(feature_vector).reshape(1, -1)

    async def get_user_stats(self, session: AsyncSession, user_id: int) -> Dict:
        """获取用户统计信息"""
        stmt = select(Rating).where(Rating.user_id == user_id)
        result = await session.execute(stmt)
        ratings = result.scalars().all()

        if not ratings:
            return {
                'avg_rating': 0,
                'rating_count': 0,
                'rating_std': 0,
                'min_rating': 1,
                'max_rating': 5,
            }

        rating_values = [r.rating for r in ratings]
        return {
            'avg_rating': float(np.mean(rating_values)),
            'rating_count': len(rating_values),
            'rating_std': float(np.std(rating_values)),
            'min_rating': float(min(rating_values)),
            'max_rating': float(max(rating_values)),
        }

    async def get_movie_stats(self, session: AsyncSession, movie_id: int) -> Dict:
        """获取电影统计信息"""
        stmt = select(Rating).where(Rating.movie_id == movie_id)
        result = await session.execute(stmt)
        ratings = result.scalars().all()

        if not ratings:
            return {
                'avg_rating': 0,
                'rating_count': 0,
            }

        rating_values = [r.rating for r in ratings]
        return {
            'avg_rating': float(np.mean(rating_values)),
            'rating_count': len(rating_values),
        }

    async def generate_recommendations_for_user(
        self,
        session: AsyncSession,
        user_id: int,
        movies: Dict[int, Dict],
        top_n: int = 10,
    ) -> List[Dict]:
        """为单个用户生成推荐"""
        print(f"  处理用户 {user_id}...")

        # 获取用户已观看的电影
        stmt_watched = select(Rating.movie_id).where(Rating.user_id == user_id)
        result_watched = await session.execute(stmt_watched)
        watched_movies = set(row[0] for row in result_watched.all())

        # 获取用户统计
        user_stats = await self.get_user_stats(session, user_id)

        # 过滤未观看的电影
        candidate_movies = [
            (mid, minfo) for mid, minfo in movies.items()
            if mid not in watched_movies
        ]

        if not candidate_movies:
            print(f"    用户 {user_id} 没有候选电影")
            return []

        # 批量提取 CF 特征
        movie_ids = [mid for mid, _ in candidate_movies]
        cf_features, valid_movie_ids = self.extract_cf_features(user_id, movie_ids)

        if cf_features is None:
            # 用户不在训练集中，返回热门电影
            print(f"    用户 {user_id} 不在训练集中，使用热门推荐")
            sorted_movies = sorted(
                candidate_movies,
                key=lambda x: x[1]['avg_rating'],
                reverse=True
            )[:top_n]

            return [
                {
                    'user_id': user_id,
                    'movie_id': mid,
                    'rank': i + 1,
                    'predicted_score': minfo['avg_rating'],
                }
                for i, (mid, minfo) in enumerate(sorted_movies)
            ]

        # 批量预测
        predictions = []

        # 先获取所有电影的特征
        movie_stats_cache = {}
        feature_vectors = []
        for i, movie_id in enumerate(valid_movie_ids):
            movie_stats_cache[movie_id] = await self.get_movie_stats(session, movie_id)
            feature_vector = self.build_features(
                user_id=user_id,
                movie_id=movie_id,
                user_stats=user_stats,
                movie_stats=movie_stats_cache[movie_id],
                cf_features=cf_features[i:i+1],
            )
            feature_vectors.append(feature_vector[0])

        # 转换为 numpy 数组
        X = np.array(feature_vectors)

        # 获取各个 GBDT 模型的预测
        xgb_pred = self.xgb_model.predict(X)
        lgb_pred = self.lgb_model.predict(X)
        cat_pred = self.cat_model.predict(X)

        # 组合成 meta-learner 的输入 (3 列: xgb_pred, lgb_pred, cat_pred)
        meta_X = np.column_stack([xgb_pred, lgb_pred, cat_pred])

        # 使用 meta-learner 进行最终预测
        final_scores = self.stacking_model.predict(meta_X)

        # 构建预测结果
        for i, movie_id in enumerate(valid_movie_ids):
            predictions.append({
                'user_id': user_id,
                'movie_id': movie_id,
                'predicted_score': float(final_scores[i]),
            })

        # 排序并取 Top N
        predictions.sort(key=lambda x: x['predicted_score'], reverse=True)
        top_predictions = predictions[:top_n]

        # 添加 rank
        for i, pred in enumerate(top_predictions):
            pred['rank'] = i + 1

        print(f"    生成了 {len(top_predictions)} 个推荐")
        return top_predictions

    async def save_recommendations(
        self,
        session: AsyncSession,
        recommendations: List[Dict],
        recommendation_date: date,
        model_version: str,
    ):
        """保存推荐结果到数据库"""
        from app.models.recommendation import Recommendation
        from sqlalchemy import delete

        if not recommendations:
            print("没有推荐需要保存")
            return

        # 获取所有用户ID
        user_ids = list(set(rec['user_id'] for rec in recommendations))
        print(f"为 {len(user_ids)} 个用户保存推荐...")

        # 删除这些用户的旧推荐
        delete_stmt = delete(Recommendation).where(Recommendation.user_id.in_(user_ids))
        delete_result = await session.execute(delete_stmt)
        print(f"删除了 {delete_result.rowcount} 条旧推荐记录")

        # 批量插入新推荐
        recommendation_objects = []
        for rec in recommendations:
            recommendation_objects.append(Recommendation(
                user_id=rec['user_id'],
                movie_id=rec['movie_id'],
                predicted_score=rec['predicted_score'],
                reason=f"每日推荐 - {model_version}"
            ))

        session.add_all(recommendation_objects)
        await session.commit()
        print(f"✓ 成功保存了 {len(recommendation_objects)} 条推荐记录到数据库")

    async def run(self, top_n: int = 10, model_version: str = "stacking_ensemble_v3"):
        """
        运行离线推荐作业

        Args:
            top_n: 为每个用户生成的推荐数量
            model_version: 模型版本标识
        """
        print("=" * 60)
        print("开始离线推荐生成作业")
        print("=" * 60)

        # 如果模型未加载，先加载
        if not self.models_loaded:
            self.load_models()

        async with async_session_factory() as session:
            # 获取所有用户
            stmt_users = select(User)
            result_users = await session.execute(stmt_users)
            users = result_users.scalars().all()
            print(f"共 {len(users)} 个用户\n")

            # 获取所有电影
            stmt_movies = select(Movie)
            result_movies = await session.execute(stmt_movies)
            movies = result_movies.scalars().all()

            movies_dict = {
                movie.id: {
                    'id': movie.id,
                    'title_cn': movie.title_cn,
                    'avg_rating': movie.rating.get('average_rating') if movie.rating else 0,
                }
                for movie in movies
            }
            print(f"共 {len(movies_dict)} 部电影\n")

            # 为所有用户生成推荐
            all_recommendations = []
            for user in users:
                recommendations = await self.generate_recommendations_for_user(
                    session=session,
                    user_id=user.id,
                    movies=movies_dict,
                    top_n=top_n,
                )
                all_recommendations.extend(recommendations)

            # 保存推荐结果
            recommendation_date = date.today()

            await self.save_recommendations(
                session=session,
                recommendations=all_recommendations,
                recommendation_date=recommendation_date,
                model_version=model_version,
            )

        print("\n" + "=" * 60)
        print("离线推荐生成作业完成！")
        print(f"总计生成: {len(all_recommendations)} 条推荐")
        print(f"推荐日期: {recommendation_date}")
        print(f"模型版本: {model_version}")
        print("=" * 60)

        return {
            'total_recommendations': len(all_recommendations),
            'recommendation_date': str(recommendation_date),
            'model_version': model_version,
            'users_count': len(users),
            'movies_count': len(movies_dict)
        }


# 便捷函数
async def generate_offline_recommendations(top_n: int = 10) -> Dict:
    """
    便捷函数：生成离线推荐

    Args:
        top_n: 为每个用户生成的推荐数量

    Returns:
        包含生成结果统计的字典
    """
    service = OfflineRecommendationService()
    result = await service.run(top_n=top_n)
    return result
