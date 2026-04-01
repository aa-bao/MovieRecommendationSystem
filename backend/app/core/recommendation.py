"""
Recommendation Engine.
Loads PyTorch models and generates personalized recommendations.
Supports SVD, NCF and Stacking ensemble models.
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

# Matrix Factorization model (must match training script)
class MatrixFactorization(nn.Module):
    def __init__(self, num_users, num_items, emb_size=100):
        super(MatrixFactorization, self).__init__()
        self.user_emb = nn.Embedding(num_users, emb_size)
        self.item_emb = nn.Embedding(num_items, emb_size)

        # Bias terms
        self.user_bias = nn.Embedding(num_users, 1)
        self.item_bias = nn.Embedding(num_items, 1)

        # Weight initialization
        self.user_emb.weight.data.uniform_(0, 0.05)
        self.item_emb.weight.data.uniform_(0, 0.05)
        self.user_bias.weight.data.uniform_(-0.01, 0.01)
        self.item_bias.weight.data.uniform_(-0.01, 0.01)

    def forward(self, u, v):
        U = self.user_emb(u)
        V = self.item_emb(v)

        b_u = self.user_bias(u).squeeze()
        b_v = self.item_bias(v).squeeze()

        # Prediction = user_vector * movie_vector + user_bias + movie_bias
        return (U * V).sum(1) + b_u + b_v


# Stacking Ensemble model
class StackingEnsemble:
    def __init__(self):
        self.model = None
        self.feature_cols = None
        self._loaded = False

    async def load_model(self) -> None:
        """Load Stacking Ensemble model"""
        if self._loaded:
            return

        model_path = settings.stacking_ensemble_path
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Stacking ensemble model file not found: {model_path}")

        try:
            import joblib
            self.model = joblib.load(model_path)
            self.feature_cols = self.model['feature_cols']
            self._loaded = True
        except Exception as e:
            print(f"Stacking ensemble model load failed: {e}")
            raise

    def predict(self, X) -> List[float]:
        """
        Predict using Stacking Ensemble model

        Args:
            X: Feature data, shape (n_samples, n_features)

        Returns:
            List of predicted ratings, range [1.0, 5.0]
        """
        if not self._loaded:
            raise RuntimeError("Stacking ensemble model not loaded")

        # Ensure feature columns match
        if X.shape[1] != len(self.feature_cols):
            raise ValueError(f"Feature count mismatch, expected {len(self.feature_cols)}, got {X.shape[1]}")

        # Predict using base models
        xgb_pred = self.model['xgb_model'].predict(X)
        lgb_pred = self.model['lgb_model'].predict(X)
        cat_pred = self.model['cat_model'].predict(X)

        # Clip predictions
        xgb_pred = self._clip_predictions(xgb_pred)
        lgb_pred = self._clip_predictions(lgb_pred)
        cat_pred = self._clip_predictions(cat_pred)

        # Generate meta features
        X_meta = self._create_meta_features(xgb_pred, lgb_pred, cat_pred)

        # Final prediction using meta learner
        predictions = self.model['meta_learner'].predict(X_meta)
        predictions = self._clip_predictions(predictions)

        return predictions.tolist()

    def _create_meta_features(self, xgb_pred, lgb_pred, cat_pred) -> List[List[float]]:
        """Create meta features"""
        return [[xgb, lgb, cat] for xgb, lgb, cat in zip(xgb_pred, lgb_pred, cat_pred)]

    def _clip_predictions(self, predictions) -> List[float]:
        """Limit predictions to range [1.0, 5.0]"""
        return [max(1.0, min(5.0, pred)) for pred in predictions]

class RecommendationEngine:
    """Recommendation Engine"""

    def __init__(self, model_path: str, encoders_path: str, model_type: str = "matrix_factorization"):
        self.model_path = model_path
        self.encoders_path = encoders_path
        self.model_type = model_type  # "matrix_factorization" or "stacking" or "xgboost" or "lightgbm" or "catboost"
        self.model = None
        self.user_encoder = None
        self.movie_encoder = None
        self._loaded = False
        self.device = torch.device("cpu") # Inference usually on CPU

        # Special handling for Stacking and GBDT models
        if model_type == "stacking":
            self.stacking_model = StackingEnsemble()
        elif model_type in ["xgboost", "lightgbm", "catboost"]:
            self.gbdt_model = None

    async def initialize(self) -> None:
        """Load model and encoders from disk"""
        if not self._loaded:
            await self.reload_model()

    async def reload_model(self) -> None:
        """Reload model"""
        if self.model_type == "stacking":
            await self.reload_stacking_model()
            return
        elif self.model_type in ["xgboost", "lightgbm", "catboost"]:
            await self.reload_gbdt_model()
            return

        if not os.path.exists(self.model_path) or not os.path.exists(self.encoders_path):
            raise FileNotFoundError(f"Model file not found: {self.model_path} or {self.encoders_path}")

        try:
            # 1. Load encoders
            with open(self.encoders_path, 'rb') as f:
                encoders = pickle.load(f)
                self.user_encoder = encoders['user_encoder']
                self.movie_encoder = encoders['movie_encoder']

            # 2. Initialize model structure
            n_users = len(self.user_encoder.classes_)
            n_items = len(self.movie_encoder.classes_)

            if self.model_type == "matrix_factorization":
                self.model = MatrixFactorization(n_users, n_items, emb_size=100)
            else:
                raise ValueError(f"Unsupported model type: {self.model_type}")

            # 3. Load model weights
            state_dict = torch.load(self.model_path, map_location=self.device, weights_only=True)
            self.model.load_state_dict(state_dict)
            self.model.to(self.device)
            self.model.eval() # Set to evaluation mode

            self._loaded = True
        except Exception as e:
            import traceback
            traceback.print_exc()
            self._loaded = True

    async def reload_gbdt_model(self) -> None:
        """Reload GBDT models (xgboost, lightgbm, catboost)"""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found: {self.model_path}")

            import joblib
            if self.model_type == "xgboost":
                self.gbdt_model = joblib.load(self.model_path)
            elif self.model_type == "lightgbm":
                import lightgbm as lgb
                self.gbdt_model = lgb.Booster(model_file=self.model_path)
            elif self.model_type == "catboost":
                from catboost import CatBoostRegressor
                self.gbdt_model = CatBoostRegressor()
                self.gbdt_model.load_model(self.model_path)

            self._loaded = True
        except Exception as e:
            print(f"{self.model_type} model load failed: {e}")
            import traceback
            traceback.print_exc()
            self._loaded = True

    async def reload_stacking_model(self) -> None:
        """Reload Stacking ensemble model"""
        try:
            await self.stacking_model.load_model()
            self._loaded = True
        except Exception as e:
            print(f"Stacking ensemble model load failed: {e}")
            import traceback
            traceback.print_exc()
            self._loaded = True

    async def get_popular_movies(
        self,
        session: AsyncSession,
        limit: int = 10,
    ) -> List[RecommendationResponse]:
        """Get popular movies (cold start fallback)"""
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
                reason="Popular Recommendation",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
                actors=movie.actors,
            )
            recommendations.append(rec)
        return recommendations

    async def get_recommendations(
        self,
        session: AsyncSession,
        user_id: int,
        n: int = 10,
    ) -> List[RecommendationResponse]:
        """Generate personalized recommendations for user"""
        from app.models.recommendation import Recommendation
        from app.models.rating import Rating
        from sqlalchemy import select, func

        print(f"\n{'='*60}")
        print(f"Recommendation Debug - User ID: {user_id}")
        print(f"{'='*60}")

        # Check user rating count
        stmt_rating_count = select(func.count(Rating.id)).where(Rating.user_id == user_id)
        rating_count = await session.scalar(stmt_rating_count)
        print(f"User {user_id} rating count: {rating_count}")

        stmt = select(Recommendation, Movie).join(
            Movie, Recommendation.movie_id == Movie.id
        ).where(Recommendation.user_id == user_id).order_by(Recommendation.predicted_score.desc()).limit(n)

        result = await session.execute(stmt)
        rows = result.all()

        if rows:
            print(f"Read {len(rows)} recommendations for user {user_id} from database")
            recommendations = []
            movie_ids = []
            for rec, movie in rows:
                movie_ids.append(movie.id)
                recommendations.append(RecommendationResponse(
                    movie_id=movie.id,
                    title_cn=movie.title_cn,
                    title_en=movie.title_en,
                    poster_image=movie.poster_image,
                    banner_image=movie.banner_image,
                    predicted_score=rec.predicted_score,
                    reason=rec.reason or "Daily Recommendation",
                    avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                    description=movie.description,
                    release_year=movie.release_year,
                    actors=movie.actors,
                ))
            print(f"Recommended movie IDs: {movie_ids}")
            print(f"{'='*60}\n")
            return recommendations

        print(f"No recommendations found for user {user_id} in database, returning popular movies")

        popular_movies = await self.get_popular_movies(session, n)
        print(f"Popular movie IDs: {[m.movie_id for m in popular_movies]}")
        print(f"{'='*60}\n")
        return popular_movies

    async def get_recommendations_from_cache(
        self,
        session: AsyncSession,
        user_id: int,
        n: int = 10,
    ) -> List[RecommendationResponse]:
        """Get recommendations from cache table"""
        from datetime import date
        from app.models.daily_recommendation import DailyRecommendation
        from sqlalchemy import select

        # Get latest recommendations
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
                reason=f"Smart recommendation based on {daily_rec.recommendation_date}",
                avg_rating=movie.rating['average_rating'] if movie.rating and 'average_rating' in movie.rating else None,
                description=movie.description,
                release_year=movie.release_year,
                actors=movie.actors,
            )
            recommendations.append(rec)

        return recommendations

# Paths configuration
encoders_path = os.path.join(os.path.dirname(settings.svd_model_path), "encoders.pkl")
recommendation_engine = RecommendationEngine(settings.svd_model_path, encoders_path)

# Stacking ensemble path
stacking_recommendation_engine = RecommendationEngine(
    settings.stacking_ensemble_path,
    encoders_path,
    model_type="stacking"
)

# XGBoost path
xgboost_recommendation_engine = RecommendationEngine(
    settings.xgboost_enhanced_path,
    encoders_path,
    model_type="xgboost"
)

# LightGBM path
lightgbm_recommendation_engine = RecommendationEngine(
    settings.lightgbm_enhanced_path,
    encoders_path,
    model_type="lightgbm"
)

# CatBoost path
catboost_recommendation_engine = RecommendationEngine(
    settings.catboost_enhanced_path,
    encoders_path,
    model_type="catboost"
)


class ModelSelector:
    """Model Selector"""

    @staticmethod
    def get_engine(model_type: str = None):
        """Get recommendation engine instance by type"""
        if model_type is None:
            model_type = settings.recommendations.default_model

        if model_type == "svd":
            return recommendation_engine
        elif model_type == "stacking":
            return stacking_recommendation_engine
        elif model_type == "xgboost":
            return xgboost_recommendation_engine
        elif model_type == "lightgbm":
            return lightgbm_recommendation_engine
        elif model_type == "catboost":
            return catboost_recommendation_engine
        else:
            raise ValueError(f"Unsupported model type: {model_type}")

    @staticmethod
    def get_model_info(model_type: str):
        """Get model info"""
        model_info = {
            "svd": {
                "name": "SVD Matrix Factorization",
                "description": "Traditional collaborative filtering algorithm",
                "version": "v1.0",
                "path": settings.svd_model_path,
                "encoder_path": encoders_path
            },
            "stacking": {
                "name": "Stacking Ensemble",
                "description": "Ensemble of multiple models",
                "version": "v3.0",
                "path": settings.stacking_ensemble_path,
                "encoder_path": encoders_path
            },
            "xgboost": {
                "name": "Enhanced XGBoost",
                "description": "Gradient boosting tree based recommendation",
                "version": "v2.0",
                "path": settings.xgboost_enhanced_path,
                "encoder_path": encoders_path
            },
            "lightgbm": {
                "name": "Enhanced LightGBM",
                "description": "Efficient gradient boosting tree algorithm",
                "version": "v2.0",
                "path": settings.lightgbm_enhanced_path,
                "encoder_path": encoders_path
            },
            "catboost": {
                "name": "Enhanced CatBoost",
                "description": "Gradient boosting tree with categorical feature handling",
                "version": "v2.0",
                "path": settings.catboost_enhanced_path,
                "encoder_path": encoders_path
            }
        }

        return model_info.get(model_type, {})

    @staticmethod
    def validate_model_file(model_type: str) -> dict:
        """Validate if model files exist"""
        info = ModelSelector.get_model_info(model_type)
        path_exists = os.path.exists(info["path"]) if "path" in info else False
        encoder_exists = os.path.exists(info["encoder_path"]) if "encoder_path" in info else False

        return {
            "model_file": path_exists,
            "encoder_file": encoder_exists,
            "all_files_exist": path_exists and encoder_exists
        }
