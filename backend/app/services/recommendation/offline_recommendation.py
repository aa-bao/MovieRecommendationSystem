from __future__ import annotations

import json
import os
import pickle
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.session import async_session_factory
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.recommendation import Recommendation
from app.models.user import User
from app.schemas.recommendation import RecommendationResponse


REPO_ROOT = Path(__file__).resolve().parents[4]
NCF_ARTIFACT_ROOT = REPO_ROOT / "dataAndModel" / "scripts" / "model" / "torch"
ACTIVE_MODEL_FILE = NCF_ARTIFACT_ROOT / "active_model.json"
BEST_CANDIDATE_FILE = NCF_ARTIFACT_ROOT / "ncf_best_candidate.json"


class MatrixFactorization(nn.Module):
    def __init__(self, num_users, num_items, emb_size=100):
        super().__init__()
        self.user_emb = nn.Embedding(num_users, emb_size)
        self.item_emb = nn.Embedding(num_items, emb_size)
        self.user_bias = nn.Embedding(num_users, 1)
        self.item_bias = nn.Embedding(num_items, 1)
        self.user_emb.weight.data.uniform_(0, 0.05)
        self.item_emb.weight.data.uniform_(0, 0.05)
        self.user_bias.weight.data.uniform_(-0.01, 0.01)
        self.item_bias.weight.data.uniform_(-0.01, 0.01)

    def forward(self, u, v):
        user_vec = self.user_emb(u)
        item_vec = self.item_emb(v)
        b_u = self.user_bias(u).squeeze()
        b_v = self.item_bias(v).squeeze()
        return (user_vec * item_vec).sum(1) + b_u + b_v


class NCF(nn.Module):
    def __init__(self, num_users, num_items, mf_dim=16, mlp_dims=(32, 16, 8), dropout=0.4):
        super().__init__()
        self.user_mf = nn.Embedding(num_users, mf_dim)
        self.item_mf = nn.Embedding(num_items, mf_dim)
        self.user_mlp = nn.Embedding(num_users, mlp_dims[0] // 2)
        self.item_mlp = nn.Embedding(num_items, mlp_dims[0] // 2)
        layers = []
        for in_dim, out_dim in zip(mlp_dims[:-1], mlp_dims[1:]):
            layers.extend([nn.Linear(in_dim, out_dim), nn.ReLU(), nn.Dropout(dropout)])
        self.mlp = nn.Sequential(*layers)
        self.predictor = nn.Linear(mf_dim + mlp_dims[-1], 1)
        self._init_weights()

    def _init_weights(self):
        for emb in [self.user_mf, self.item_mf, self.user_mlp, self.item_mlp]:
            nn.init.normal_(emb.weight, std=0.01)
        for layer in self.mlp:
            if isinstance(layer, nn.Linear):
                nn.init.xavier_uniform_(layer.weight)
                nn.init.zeros_(layer.bias)
        nn.init.xavier_uniform_(self.predictor.weight)
        nn.init.zeros_(self.predictor.bias)

    def forward(self, users, items):
        mf_vec = self.user_mf(users) * self.item_mf(items)
        mlp_vec = torch.cat([self.user_mlp(users), self.item_mlp(items)], dim=-1)
        mlp_vec = self.mlp(mlp_vec)
        out = self.predictor(torch.cat([mf_vec, mlp_vec], dim=-1)).squeeze(-1)
        return 1.0 + 4.0 * torch.sigmoid(out)


class OfflineRecommendationService:
    def __init__(
        self,
        stacking_model_name: str = "stacking_ensemble_pre.pkl",
        feature_columns_name: str = "feature_columns_enhanced.pkl",
        torch_model_name: str = "SVD_model_pytorch.pth",
        encoders_name: str = "encoders.pkl",
        ncf_model_name: str = "NCF_model_pytorch.pth",
        ncf_encoders_name: str = "NCF_encoders.pkl",
    ):
        # Use backend configured artifact paths for Stacking/SVD models.
        # These paths point to backend/app/models/ml by default.
        self.stacking_model_path = Path(settings.stacking_ensemble_path)
        self.feature_columns_path = Path(settings.feature_columns_path)
        self.torch_model_path = Path(settings.svd_model_path)
        self.encoders_path = Path(settings.encoders_path)
        self.ncf_model_path = NCF_ARTIFACT_ROOT / ncf_model_name
        self.ncf_encoders_path = NCF_ARTIFACT_ROOT / ncf_encoders_name

        self.device = torch.device("cpu")
        self._stacking_cache = None
        self._svd_cache = None
        self._ncf_cache: dict[Tuple[str, str], dict] = {}
        self._movie_stats_cache: Dict[int, Dict[str, float]] = {}

    def _read_json(self, path: Path) -> Optional[dict]:
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def resolve_model_version(self, model_version: Optional[str]) -> str:
        if model_version and model_version != "active":
            return model_version
        active = self._read_json(ACTIVE_MODEL_FILE)
        if active and active.get("model_id"):
            return active["model_id"]
        return settings.recommendations.default_model

    def _resolve_artifact(self, model_version: Optional[str]) -> dict:
        version = self.resolve_model_version(model_version)
        if version in {"ncf_best", "active"}:
            active = self._read_json(ACTIVE_MODEL_FILE)
            if active and active.get("model_path"):
                return {
                    "kind": "ncf",
                    "model_id": active.get("model_id", "ncf_best"),
                    "model_path": active["model_path"],
                    "encoder_path": active["encoder_path"],
                    "artifact_dir": active.get("artifact_dir"),
                }
            best = self._read_json(BEST_CANDIDATE_FILE)
            if best:
                return {
                    "kind": "ncf",
                    "model_id": "ncf_best",
                    "model_path": best["model_path"],
                    "encoder_path": best["encoder_path"],
                    "artifact_dir": best.get("artifact_dir"),
                }
            version = "ncf"

        if version in {"ncf", "ncf_baseline"}:
            return {
                "kind": "ncf",
                "model_id": "ncf",
                "model_path": str(self.ncf_model_path),
                "encoder_path": str(self.ncf_encoders_path),
                "artifact_dir": str(NCF_ARTIFACT_ROOT),
            }

        if version in {"stacking", "stacking_ensemble_v3"}:
            return {
                "kind": "stacking",
                "model_id": "stacking_ensemble_v3",
                "model_path": str(self.stacking_model_path),
                "feature_path": str(self.feature_columns_path),
            }

        if version == "svd":
            return {
                "kind": "svd",
                "model_id": "svd",
                "model_path": str(self.torch_model_path),
                "encoder_path": str(self.encoders_path),
            }

        raise ValueError(f"Unsupported model version: {model_version}")

    def _load_stacking_model(self):
        if self._stacking_cache is not None:
            return self._stacking_cache
        if not self.stacking_model_path.exists():
            raise FileNotFoundError(f"Stacking model not found: {self.stacking_model_path}")
        model_data = joblib.load(self.stacking_model_path)
        if isinstance(model_data, dict):
            feature_cols = model_data.get("feature_cols")
            if feature_cols is None and self.feature_columns_path.exists():
                feature_cols = joblib.load(self.feature_columns_path)
        else:
            raise ValueError("Unexpected stacking model format")
        self._stacking_cache = {"model": model_data, "feature_cols": feature_cols}
        return self._stacking_cache

    def _load_svd_model(self):
        if self._svd_cache is not None:
            return self._svd_cache
        if not self.torch_model_path.exists() or not self.encoders_path.exists():
            raise FileNotFoundError(f"SVD files not found: {self.torch_model_path}, {self.encoders_path}")
        with self.encoders_path.open("rb") as f:
            encoders = pickle.load(f)
        n_users = len(encoders["user_encoder"].classes_)
        n_items = len(encoders["movie_encoder"].classes_)
        model = MatrixFactorization(n_users, n_items, emb_size=100)
        state_dict = torch.load(self.torch_model_path, map_location=self.device)
        model.load_state_dict(state_dict)
        model.to(self.device)
        model.eval()
        self._svd_cache = {"model": model, "encoders": encoders}
        return self._svd_cache

    def _load_ncf_artifact(self, artifact: dict) -> dict:
        cache_key = (artifact["model_path"], artifact["encoder_path"])
        if cache_key in self._ncf_cache:
            return self._ncf_cache[cache_key]

        model_path = Path(artifact["model_path"])
        encoder_path = Path(artifact["encoder_path"])
        if not model_path.exists() or not encoder_path.exists():
            raise FileNotFoundError(f"NCF files not found: {model_path}, {encoder_path}")

        with encoder_path.open("rb") as f:
            encoders = pickle.load(f)
        meta_path = Path(artifact.get("artifact_dir") or model_path.parent) / "NCF_meta.json"
        meta = self._read_json(meta_path) or {}
        n_users = len(encoders["user_encoder"].classes_)
        n_items = len(encoders["movie_encoder"].classes_)
        model = NCF(
            n_users,
            n_items,
            mf_dim=int(meta.get("mf_dim", 16)),
            mlp_dims=tuple(meta.get("mlp_dims", [32, 16, 8])),
            dropout=float(meta.get("dropout", 0.4)),
        )
        state_dict = torch.load(model_path, map_location=self.device)
        model.load_state_dict(state_dict)
        model.to(self.device)
        model.eval()
        payload = {"model": model, "encoders": encoders, "meta": meta, "artifact": artifact}
        self._ncf_cache[cache_key] = payload
        return payload

    async def get_popular_movies(self, session: AsyncSession, limit: int = 10) -> List[RecommendationResponse]:
        stmt = select(Movie).order_by(func.json_extract(Movie.rating, "$.average_rating").desc()).limit(limit)
        result = await session.execute(stmt)
        movies = result.scalars().all()
        return [self._movie_to_response(movie, reason="Popular Recommendation") for movie in movies]

    async def get_hot_movies(self, session: AsyncSession, limit: int = 10) -> List[RecommendationResponse]:
        max_ts = await session.scalar(select(func.max(Rating.timestamp)))
        if not max_ts:
            return await self.get_popular_movies(session, limit=limit)

        unit = 1000 if max_ts > 10**12 else 1
        cutoff = max_ts - 7 * 24 * 3600 * unit
        recent_count = func.count(Rating.id)
        stmt = (
            select(Movie, recent_count.label("rating_count"))
            .join(Rating, Rating.movie_id == Movie.id)
            .where(Rating.timestamp.is_not(None))
            .where(Rating.timestamp >= cutoff)
            .group_by(Movie.id)
            .order_by(recent_count.desc(), Movie.id.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        rows = result.all()
        if not rows:
            return await self.get_popular_movies(session, limit=limit)
        return [self._movie_to_response(movie, reason="Hot content") for movie, _count in rows]

    def _movie_to_response(self, movie: Movie, reason: str, predicted_score: float | None = None) -> RecommendationResponse:
        avg_rating = None
        if movie.rating and isinstance(movie.rating, dict):
            avg_rating = movie.rating.get("average_rating")
        return RecommendationResponse(
            movie_id=movie.id,
            title_cn=movie.title_cn,
            title_en=movie.title_en,
            poster_image=movie.poster_image,
            banner_image=movie.banner_image,
            predicted_score=predicted_score,
            reason=reason,
            avg_rating=avg_rating,
            description=movie.description,
            release_year=movie.release_year,
            actors=movie.actors,
        )

    async def _build_movie_map(self, session: AsyncSession) -> Dict[int, Dict[str, Any]]:
        stmt = select(Movie)
        result = await session.execute(stmt)
        movies = result.scalars().all()
        movie_map = {}
        for movie in movies:
            rating_count = 0
            if movie.rating and isinstance(movie.rating, dict):
                rating_count = movie.rating.get("rating_count") or movie.rating.get("total_ratings") or 0
            movie_map[movie.id] = {
                "movie": movie,
                "avg_rating": movie.rating.get("average_rating") if movie.rating and isinstance(movie.rating, dict) else 0,
                "rating_count": int(rating_count or 0),
            }
        return movie_map

    async def _load_user_watched_ids(self, session: AsyncSession, user_id: int) -> set[int]:
        stmt = select(Rating.movie_id).where(Rating.user_id == user_id)
        result = await session.execute(stmt)
        return {row[0] for row in result.all()}

    async def _user_stats(self, session: AsyncSession, user_id: int) -> Dict[str, float]:
        stmt = select(Rating).where(Rating.user_id == user_id)
        result = await session.execute(stmt)
        ratings = result.scalars().all()
        if not ratings:
            return {"avg_rating": 0, "rating_count": 0, "rating_std": 0, "min_rating": 1, "max_rating": 5}
        values = [r.rating for r in ratings]
        return {
            "avg_rating": float(np.mean(values)),
            "rating_count": len(values),
            "rating_std": float(np.std(values)),
            "min_rating": float(min(values)),
            "max_rating": float(max(values)),
        }

    async def _movie_stats(self, session: AsyncSession, movie_id: int) -> Dict[str, float]:
        cached = self._movie_stats_cache.get(movie_id)
        if cached is not None:
            return cached
        stmt = select(Rating).where(Rating.movie_id == movie_id)
        result = await session.execute(stmt)
        ratings = result.scalars().all()
        if not ratings:
            payload = {"avg_rating": 0, "rating_count": 0}
            self._movie_stats_cache[movie_id] = payload
            return payload
        values = [r.rating for r in ratings]
        payload = {"avg_rating": float(np.mean(values)), "rating_count": len(values)}
        self._movie_stats_cache[movie_id] = payload
        return payload

    def _build_feature_vector(self, feature_cols: List[str], features: Dict[str, float]) -> np.ndarray:
        return np.array([features.get(col, 0) for col in feature_cols], dtype=float).reshape(1, -1)

    async def _recommend_with_stacking(self, session: AsyncSession, user_id: int, candidate_movies: List[tuple], top_n: int) -> List[dict]:
        cache = self._load_stacking_model()
        model = cache["model"]
        feature_cols = cache["feature_cols"] or []

        watched = await self._load_user_watched_ids(session, user_id)
        user_stats = await self._user_stats(session, user_id)
        rows = []
        ordered_movie_ids = []
        ordered_movies = []
        for movie_id, info in candidate_movies:
            if movie_id in watched:
                continue
            ordered_movie_ids.append(movie_id)
            ordered_movies.append(info["movie"])
            rows.append(
                {
                    "user_id": user_id,
                    "movie_id": movie_id,
                    "user_avg_rating": user_stats["avg_rating"],
                    "user_rating_count": user_stats["rating_count"],
                    "user_rating_std": user_stats["rating_std"],
                    "user_min_rating": user_stats["min_rating"],
                    "user_max_rating": user_stats["max_rating"],
                    "movie_avg_rating": info.get("avg_rating", 0),
                    "movie_rating_count": info.get("rating_count", 0),
                }
            )

        if not rows:
            return []

        X = pd.DataFrame(rows)
        X = X.reindex(columns=feature_cols, fill_value=0)
        xgb_pred = model["xgb_model"].predict(X)
        lgb_pred = model["lgb_model"].predict(X)
        cat_pred = model["cat_model"].predict(X)
        meta_cols = list(getattr(model["meta_learner"], "feature_names_in_", []))
        if len(meta_cols) == 3:
            meta_X = pd.DataFrame(
                {
                    meta_cols[0]: xgb_pred,
                    meta_cols[1]: lgb_pred,
                    meta_cols[2]: cat_pred,
                }
            )
        else:
            meta_X = np.column_stack([xgb_pred, lgb_pred, cat_pred])
        final_scores = model["meta_learner"].predict(meta_X)

        predictions = []
        for movie_id, movie, score in zip(ordered_movie_ids, ordered_movies, final_scores):
            predictions.append(
                {
                    "user_id": user_id,
                    "movie_id": movie_id,
                    "movie": movie,
                    "predicted_score": float(score),
                }
            )

        predictions.sort(key=lambda item: item["predicted_score"], reverse=True)
        return predictions[:top_n]

    async def _recommend_with_svd(self, session: AsyncSession, user_id: int, candidate_movies: List[tuple], top_n: int) -> List[dict]:
        cache = self._load_svd_model()
        model = cache["model"]
        user_encoder = cache["encoders"]["user_encoder"]
        movie_encoder = cache["encoders"]["movie_encoder"]

        str_user_id = str(user_id)
        if str_user_id not in user_encoder.classes_:
            return []

        user_idx = user_encoder.transform([str_user_id])[0]
        movie_ids = []
        movie_indices = []
        movies = []
        watched = await self._load_user_watched_ids(session, user_id)
        for movie_id, info in candidate_movies:
            if movie_id in watched:
                continue
            if str(movie_id) not in movie_encoder.classes_:
                continue
            movie_ids.append(movie_id)
            movie_indices.append(movie_encoder.transform([str(movie_id)])[0])
            movies.append(info["movie"])

        if not movie_ids:
            return []

        user_tensor = torch.tensor([user_idx] * len(movie_indices), dtype=torch.long).to(self.device)
        movie_tensor = torch.tensor(movie_indices, dtype=torch.long).to(self.device)
        with torch.no_grad():
            preds = model(user_tensor, movie_tensor).cpu().numpy()

        results = []
        for movie_id, movie, score in zip(movie_ids, movies, preds):
            results.append({"user_id": user_id, "movie_id": movie_id, "movie": movie, "predicted_score": float(score)})
        results.sort(key=lambda item: item["predicted_score"], reverse=True)
        return results[:top_n]

    async def _recommend_with_ncf(self, session: AsyncSession, user_id: int, candidate_movies: List[tuple], top_n: int, artifact: dict) -> List[dict]:
        payload = self._load_ncf_artifact(artifact)
        model = payload["model"]
        user_encoder = payload["encoders"]["user_encoder"]
        movie_encoder = payload["encoders"]["movie_encoder"]

        watched = await self._load_user_watched_ids(session, user_id)
        str_user_id = str(user_id)
        if str_user_id not in user_encoder.classes_:
            return []

        user_idx = user_encoder.transform([str_user_id])[0]
        movie_ids = []
        movie_indices = []
        movies = []
        for movie_id, info in candidate_movies:
            if movie_id in watched:
                continue
            if str(movie_id) not in movie_encoder.classes_:
                continue
            movie_ids.append(movie_id)
            movie_indices.append(movie_encoder.transform([str(movie_id)])[0])
            movies.append(info["movie"])

        if not movie_ids:
            return []

        user_tensor = torch.tensor([user_idx] * len(movie_indices), dtype=torch.long).to(self.device)
        movie_tensor = torch.tensor(movie_indices, dtype=torch.long).to(self.device)
        with torch.no_grad():
            preds = model(user_tensor, movie_tensor).cpu().numpy()

        results = []
        for movie_id, movie, score in zip(movie_ids, movies, preds):
            results.append({"user_id": user_id, "movie_id": movie_id, "movie": movie, "predicted_score": float(score)})
        results.sort(key=lambda item: item["predicted_score"], reverse=True)
        return results[:top_n]

    async def generate_recommendations_for_user(
        self,
        session: AsyncSession,
        user_id: int,
        movies: Dict[int, Dict],
        top_n: int = 10,
        model_version: Optional[str] = None,
        hot_fill: bool = True,
    ) -> List[Dict]:
        candidate_movies = [(mid, info) for mid, info in movies.items()]
        artifact = self._resolve_artifact(model_version)

        if artifact["kind"] == "ncf":
            predictions = await self._recommend_with_ncf(session, user_id, candidate_movies, top_n, artifact)
        elif artifact["kind"] == "svd":
            predictions = await self._recommend_with_svd(session, user_id, candidate_movies, top_n)
        else:
            predictions = await self._recommend_with_stacking(session, user_id, candidate_movies, top_n)

        if not predictions:
            hot_movies = await self.get_hot_movies(session, limit=top_n)
            return [
                {"user_id": user_id, "movie_id": rec.movie_id, "rank": idx + 1, "predicted_score": rec.predicted_score or 0.0}
                for idx, rec in enumerate(hot_movies[:top_n])
            ]

        results = []
        used_movie_ids = set()
        for idx, item in enumerate(predictions[:top_n]):
            used_movie_ids.add(item["movie_id"])
            results.append(
                {
                    "user_id": user_id,
                    "movie_id": item["movie_id"],
                    "predicted_score": float(item["predicted_score"]),
                }
            )

        if hot_fill and len(results) < top_n:
            watched = await self._load_user_watched_ids(session, user_id)
            hot_movies = await self.get_hot_movies(session, limit=top_n * 2)
            for rec in hot_movies:
                if len(results) >= top_n:
                    break
                if rec.movie_id in used_movie_ids or rec.movie_id in watched:
                    continue
                results.append(
                    {
                        "user_id": user_id,
                        "movie_id": rec.movie_id,
                        "predicted_score": float(rec.predicted_score or 0.0),
                    }
                )
                used_movie_ids.add(rec.movie_id)

        for idx, rec in enumerate(results):
            rec["rank"] = idx + 1
        return results[:top_n]

    async def save_recommendations(
        self,
        session: AsyncSession,
        recommendations: List[Dict],
        recommendation_date: datetime,
        model_version: str,
    ):
        if not recommendations:
            return
        user_ids = sorted({rec["user_id"] for rec in recommendations})
        await session.execute(Recommendation.__table__.delete().where(Recommendation.user_id.in_(user_ids)))
        await session.flush()

        objects = [
            Recommendation(
                user_id=rec["user_id"],
                movie_id=rec["movie_id"],
                predicted_score=rec["predicted_score"],
                reason=f"Offline recommendation - {model_version}",
            )
            for rec in recommendations
        ]
        session.add_all(objects)
        await session.commit()

    async def run(
        self,
        top_n: int = 10,
        model_version: Optional[str] = None,
        hot_fill: bool = True,
        batch_size: int = 1000,
        progress_every: int = 20,
        progress_callback=None,
    ):
        model_version = self.resolve_model_version(model_version)
        async with async_session_factory() as session:
            users = (await session.execute(select(User))).scalars().all()
            movies = await self._build_movie_map(session)
            total_users = len(users)
            processed_users = 0
            total_recommendations = 0

            if progress_callback:
                await progress_callback(processed_users, total_users)

            for start in range(0, total_users, batch_size):
                batch_users = users[start:start + batch_size]
                batch_recommendations: List[Dict] = []
                batch_processed = 0

                for user in batch_users:
                    recs = await self.generate_recommendations_for_user(
                        session=session,
                        user_id=user.id,
                        movies=movies,
                        top_n=top_n,
                        model_version=model_version,
                        hot_fill=hot_fill,
                    )
                    batch_recommendations.extend(recs)
                    batch_processed += 1
                    processed_users += 1
                    if progress_callback and (processed_users % progress_every == 0 or processed_users == total_users):
                        await progress_callback(processed_users, total_users)

                await self.save_recommendations(
                    session=session,
                    recommendations=batch_recommendations,
                    recommendation_date=datetime.utcnow(),
                    model_version=model_version,
                )

                total_recommendations += len(batch_recommendations)

        return {
            "total_recommendations": total_recommendations,
            "model_version": model_version,
            "users_count": total_users,
            "movies_count": len(movies),
        }


async def generate_offline_recommendations(top_n: int = 10, model_version: Optional[str] = None) -> Dict:
    service = OfflineRecommendationService()
    return await service.run(top_n=top_n, model_version=model_version)
