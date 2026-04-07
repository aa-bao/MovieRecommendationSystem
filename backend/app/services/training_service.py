from __future__ import annotations

import asyncio
import json
import pickle
import shutil
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import DataLoader, Dataset
from sqlalchemy import select, update

from app.db.session import async_session_factory
from app.models.recommendation_task import RecommendationTask as DBRecommendationTask, TaskStatus
from app.services.recommendation.offline_recommendation import NCF


REPO_ROOT = Path(__file__).resolve().parents[3]
TRAIN_DATA_PATH = REPO_ROOT / "dataAndModel" / "data" / "processed" / "train_data.csv"
NCF_ARTIFACT_ROOT = REPO_ROOT / "dataAndModel" / "scripts" / "model" / "torch"
NCF_CANDIDATE_ROOT = NCF_ARTIFACT_ROOT / "candidates"
BEST_CANDIDATE_FILE = NCF_ARTIFACT_ROOT / "ncf_best_candidate.json"
ACTIVE_MODEL_FILE = NCF_ARTIFACT_ROOT / "active_model.json"
LEGACY_MODEL_ID_MAP = {
    "stacking": "stacking_ensemble_v3",
}


class RatingDataset(Dataset):
    def __init__(self, users, items, ratings):
        self.users = torch.tensor(users, dtype=torch.long)
        self.items = torch.tensor(items, dtype=torch.long)
        self.ratings = torch.tensor(ratings, dtype=torch.float32)

    def __len__(self):
        return len(self.ratings)

    def __getitem__(self, idx):
        return self.users[idx], self.items[idx], self.ratings[idx]


@dataclass
class ModelRecord:
    model_id: str
    name: str
    description: str
    version: str
    model_path: str
    encoder_path: str
    feature_path: str | None = None
    status: Dict[str, bool] | None = None
    is_default: bool = False
    artifact_dir: str | None = None


class TrainingService:
    def __init__(self):
        self.max_training_rows = 200_000
        self.device = torch.device("cpu")
        self._grid = [
            {"model_id": "ncf_compact", "mf_dim": 16, "mlp_dims": (32, 16, 8), "dropout": 0.4, "lr": 1e-4, "epochs": 2},
            {"model_id": "ncf_balanced", "mf_dim": 16, "mlp_dims": (64, 32, 16), "dropout": 0.35, "lr": 1e-4, "epochs": 2},
            {"model_id": "ncf_wide", "mf_dim": 32, "mlp_dims": (64, 32, 16), "dropout": 0.4, "lr": 5e-5, "epochs": 2},
        ]
        NCF_ARTIFACT_ROOT.mkdir(parents=True, exist_ok=True)
        NCF_CANDIDATE_ROOT.mkdir(parents=True, exist_ok=True)

    def _base_model_records(self) -> Dict[str, ModelRecord]:
        from app.config import settings

        return {
            "stacking_ensemble_v3": ModelRecord(
                model_id="stacking_ensemble_v3",
                name="Stacking Ensemble V3",
                description="Existing stacked recommendation model",
                version="v3.0",
                model_path=str(settings.stacking_ensemble_path),
                encoder_path=str(settings.encoders_path),
                feature_path=str(settings.feature_columns_path),
                is_default=False,
            ),
            "svd": ModelRecord(
                model_id="svd",
                name="SVD",
                description="Torch matrix factorization baseline",
                version="v1.0",
                model_path=str(settings.svd_model_path),
                encoder_path=str(settings.encoders_path),
                is_default=False,
            ),
            "ncf": ModelRecord(
                model_id="ncf",
                name="NCF",
                description="Baseline NCF artifact generated from the notebook",
                version="v1.0",
                model_path=str(NCF_ARTIFACT_ROOT / "NCF_model_pytorch.pth"),
                encoder_path=str(NCF_ARTIFACT_ROOT / "NCF_encoders.pkl"),
                artifact_dir=str(NCF_ARTIFACT_ROOT),
                is_default=False,
            ),
            "xgboost": ModelRecord(
                model_id="xgboost",
                name="Enhanced XGBoost",
                description="Gradient boosting tree model",
                version="v2.0",
                model_path=str(settings.xgboost_enhanced_path),
                encoder_path=str(settings.encoders_path),
                feature_path=str(settings.feature_columns_path),
                is_default=False,
            ),
            "lightgbm": ModelRecord(
                model_id="lightgbm",
                name="Enhanced LightGBM",
                description="Efficient gradient boosting tree model",
                version="v2.0",
                model_path=str(settings.lightgbm_enhanced_path),
                encoder_path=str(settings.encoders_path),
                feature_path=str(settings.feature_columns_path),
                is_default=False,
            ),
            "catboost": ModelRecord(
                model_id="catboost",
                name="Enhanced CatBoost",
                description="Categorical-friendly gradient boosting model",
                version="v2.0",
                model_path=str(settings.catboost_enhanced_path),
                encoder_path=str(settings.encoders_path),
                feature_path=str(settings.feature_columns_path),
                is_default=False,
            ),
        }

    def normalize_model_id(self, model_id: str | None) -> str:
        if not model_id:
            return "stacking_ensemble_v3"
        return LEGACY_MODEL_ID_MAP.get(model_id, model_id)

    def _protected_model_ids(self) -> set[str]:
        return {"active"}

    def _read_json(self, path: Path) -> Optional[dict]:
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _write_json(self, path: Path, payload: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def _resolve_record(self, model_id: str) -> Optional[ModelRecord]:
        model_id = self.normalize_model_id(model_id)
        records = self._base_model_records()
        if model_id in records:
            return records[model_id]

        if model_id == "ncf_best":
            best = self.get_best_candidate()
            if not best:
                return None
            return ModelRecord(
                model_id="ncf_best",
                name=best.get("name", "NCF Best Candidate"),
                description="Best candidate from auto tuning",
                version=best.get("version", "v1.0"),
                model_path=best["model_path"],
                encoder_path=best["encoder_path"],
                artifact_dir=best.get("artifact_dir"),
                status={"model_file": Path(best["model_path"]).exists(), "encoder_file": Path(best["encoder_path"]).exists()},
            )

        if model_id == "active":
            active = self.get_active_model()
            if active:
                return self._resolve_record(active["model_id"]) if active["model_id"] != "active" else None
            from app.config import settings
            return self._resolve_record(self.normalize_model_id(settings.recommendations.default_model))

        return None

    def list_available_models(self) -> List[dict]:
        from app.config import settings

        records = self._base_model_records()
        best = self.get_best_candidate()
        if best:
            records["ncf_best"] = ModelRecord(
                model_id="ncf_best",
                name=best.get("name", "NCF Best Candidate"),
                description="Best candidate from auto tuning",
                version=best.get("version", "v1.0"),
                model_path=best["model_path"],
                encoder_path=best["encoder_path"],
                artifact_dir=best.get("artifact_dir"),
            )

        active = self.get_active_model()
        active_id = self.normalize_model_id(active.get("model_id") if active else settings.recommendations.default_model)

        models = []
        for model_id, record in records.items():
            status = self.validate_model_files(model_id)
            models.append({
                "type": model_id,
                "name": record.name,
                "description": record.description,
                "version": record.version,
                "status": status,
                "is_default": model_id == active_id,
                "deletable": model_id not in self._protected_model_ids(),
                "artifact_dir": record.artifact_dir,
            })
        return models

    def validate_model_files(self, model_id: str) -> dict:
        record = self._resolve_record(model_id)
        if not record:
            return {"model_file": False, "encoder_file": False, "all_files_exist": False}

        model_ok = Path(record.model_path).exists()
        encoder_ok = Path(record.encoder_path).exists()
        feature_ok = True if not record.feature_path else Path(record.feature_path).exists()
        return {
            "model_file": model_ok,
            "encoder_file": encoder_ok,
            "feature_file": feature_ok,
            "all_files_exist": model_ok and encoder_ok and feature_ok,
        }

    def get_active_model(self) -> Optional[dict]:
        active = self._read_json(ACTIVE_MODEL_FILE)
        if active:
            active["model_id"] = self.normalize_model_id(active.get("model_id"))
            return active
        return None

    def get_best_candidate(self) -> Optional[dict]:
        candidate = self._read_json(BEST_CANDIDATE_FILE)
        if candidate:
            return candidate
        return None

    def set_active_model(self, model_id: str) -> dict:
        model_id = self.normalize_model_id(model_id)
        record = self._resolve_record(model_id)
        if not record:
            raise ValueError(f"Unsupported model_id: {model_id}")

        payload = {
            "model_id": model_id,
            "name": record.name,
            "version": record.version,
            "model_path": record.model_path,
            "encoder_path": record.encoder_path,
            "feature_path": record.feature_path,
            "artifact_dir": record.artifact_dir,
            "updated_at": datetime.utcnow().isoformat(),
        }
        self._write_json(ACTIVE_MODEL_FILE, payload)
        return payload

    def _is_under_project_model_dir(self, file_path: Path) -> bool:
        backend_model_root = (REPO_ROOT / "backend" / "app" / "models" / "ml").resolve()
        try:
            file_path.resolve().relative_to(backend_model_root)
            return True
        except ValueError:
            return False

    def _is_under_ncf_artifact_root(self, file_path: Path) -> bool:
        try:
            file_path.resolve().relative_to(NCF_ARTIFACT_ROOT.resolve())
            return True
        except ValueError:
            return False

    def delete_model(self, model_id: str) -> dict:
        model_id = self.normalize_model_id(model_id)
        protected_model_ids = self._protected_model_ids()
        if model_id in protected_model_ids:
            raise ValueError(f"Model {model_id} is protected and cannot be deleted")

        record = self._resolve_record(model_id)
        if not record:
            raise ValueError(f"Model {model_id} not found")

        active = self.get_active_model()
        is_active_target = bool(active and self.normalize_model_id(active.get("model_id")) == model_id)

        deleted_paths: list[str] = []
        artifact_dir = Path(record.artifact_dir).resolve() if record.artifact_dir else None
        if artifact_dir and artifact_dir.exists():
            if self._is_under_project_model_dir(artifact_dir) or artifact_dir.is_relative_to(NCF_CANDIDATE_ROOT.resolve()):
                shutil.rmtree(artifact_dir, ignore_errors=True)
                deleted_paths.append(str(artifact_dir))

        model_path = Path(record.model_path).resolve()
        if model_path.exists() and (
            self._is_under_project_model_dir(model_path)
            or model_path.is_relative_to(NCF_CANDIDATE_ROOT.resolve())
            or self._is_under_ncf_artifact_root(model_path)
        ):
            model_path.unlink(missing_ok=True)
            deleted_paths.append(str(model_path))

        if model_id == "ncf_best" and BEST_CANDIDATE_FILE.exists():
            BEST_CANDIDATE_FILE.unlink(missing_ok=True)
            deleted_paths.append(str(BEST_CANDIDATE_FILE.resolve()))

        if not deleted_paths:
            raise ValueError("No deletable files found for this model")

        if is_active_target:
            self.set_active_model("stacking_ensemble_v3")

        return {"model_id": model_id, "deleted_paths": deleted_paths}

    async def start_auto_tune(self) -> str:
        task_id = f"auto_tune_{uuid.uuid4().hex[:12]}"
        async with async_session_factory() as session:
            session.add(
                DBRecommendationTask(
                    task_id=task_id,
                    model_type="ncf_auto_tune",
                    status=TaskStatus.PENDING,
                    start_time=datetime.utcnow(),
                    progress=0,
                    total_users=len(self._grid),
                    processed_users=0,
                )
            )
            await session.commit()

        asyncio.create_task(self.run_auto_tune(task_id))
        return task_id

    async def get_task_status(self, task_id: str) -> dict:
        async with async_session_factory() as session:
            result = await session.execute(
                select(DBRecommendationTask).where(DBRecommendationTask.task_id == task_id)
            )
            row = result.scalar_one_or_none()
            if not row:
                raise ValueError(f"Task {task_id} not found")

            payload = {
                "task_id": row.task_id,
                "model_type": row.model_type,
                "status": row.status.value.lower(),
                "start_time": row.start_time.isoformat() if row.start_time else None,
                "end_time": row.end_time.isoformat() if row.end_time else None,
                "progress": row.progress,
                "total_users": row.total_users,
                "processed_users": row.processed_users,
                "error_message": row.error_message,
                "updated_at": row.updated_at.isoformat() if row.updated_at else None,
            }
        payload["best_candidate"] = self.get_best_candidate()
        return payload

    async def run_auto_tune(self, task_id: str) -> None:
        best_summary: Optional[dict] = None
        try:
            def _rmse(payload: dict) -> float:
                if "best_val_rmse" in payload:
                    return float(payload["best_val_rmse"])
                if "val_rmse" in payload:
                    return float(payload["val_rmse"])
                return float("inf")

            for index, params in enumerate(self._grid, start=1):
                candidate_dir = NCF_CANDIDATE_ROOT / task_id / params["model_id"]
                candidate_dir.mkdir(parents=True, exist_ok=True)
                summary = await asyncio.to_thread(self._train_candidate_sync, candidate_dir, params)
                summary["artifact_dir"] = str(candidate_dir)
                summary["model_id"] = params["model_id"]
                summary["version"] = summary.get("version", "v1.0")
                if (not best_summary) or (_rmse(summary) < _rmse(best_summary)):
                    best_summary = summary
                await self._update_task(
                    task_id,
                    status=TaskStatus.RUNNING,
                    progress=int(index / len(self._grid) * 100),
                    processed_users=index,
                    total_users=len(self._grid),
                    error_message=None,
                )

            if best_summary:
                self._write_json(BEST_CANDIDATE_FILE, best_summary)
                self.set_active_model("ncf_best")

            await self._update_task(
                task_id,
                status=TaskStatus.COMPLETED,
                progress=100,
                processed_users=len(self._grid),
                total_users=len(self._grid),
                end_time=datetime.utcnow(),
                error_message=None,
            )
        except Exception as exc:
            await self._update_task(
                task_id,
                status=TaskStatus.FAILED,
                error_message=str(exc),
                end_time=datetime.utcnow(),
            )
            raise

    async def _update_task(self, task_id: str, **values: Any) -> None:
        async with async_session_factory() as session:
            payload = dict(values)
            if "status" in payload and isinstance(payload["status"], TaskStatus):
                payload["status"] = payload["status"]
            if "start_time" not in payload and "end_time" not in payload:
                payload["updated_at"] = datetime.utcnow()
            await session.execute(
                update(DBRecommendationTask)
                .where(DBRecommendationTask.task_id == task_id)
                .values(**payload)
            )
            await session.commit()

    def _load_training_frame(self) -> pd.DataFrame:
        if not TRAIN_DATA_PATH.exists():
            raise FileNotFoundError(f"Training data not found: {TRAIN_DATA_PATH}")

        df = pd.read_csv(TRAIN_DATA_PATH)
        required = ["userId", "movieId", "rating"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        if "timestamp" in df.columns:
            df = df[["userId", "movieId", "rating", "timestamp"]].dropna()
            df = df.sort_values(["userId", "movieId", "timestamp"])
        else:
            df = df[["userId", "movieId", "rating"]].dropna()

        df["userId"] = df["userId"].astype(str)
        df["movieId"] = df["movieId"].astype(str)
        df = df.drop_duplicates(["userId", "movieId"], keep="last").copy()

        if len(df) > self.max_training_rows:
            df = df.sample(n=self.max_training_rows, random_state=42).copy()
        return df

    def _train_candidate_sync(self, candidate_dir: Path, params: dict) -> dict:
        df = self._load_training_frame()
        user_encoder = LabelEncoder()
        movie_encoder = LabelEncoder()
        df["user_idx"] = user_encoder.fit_transform(df["userId"])
        df["movie_idx"] = movie_encoder.fit_transform(df["movieId"])

        stratify = df["rating"] if df["rating"].nunique() > 1 else None
        train_df, val_df = train_test_split(
            df,
            test_size=0.2,
            random_state=42,
            stratify=stratify,
        )

        train_ds = RatingDataset(train_df["user_idx"].values, train_df["movie_idx"].values, train_df["rating"].values)
        val_ds = RatingDataset(val_df["user_idx"].values, val_df["movie_idx"].values, val_df["rating"].values)
        train_loader = DataLoader(train_ds, batch_size=4096, shuffle=True, num_workers=0)
        val_loader = DataLoader(val_ds, batch_size=4096, shuffle=False, num_workers=0)

        model = NCF(
            num_users=int(df["user_idx"].nunique()),
            num_items=int(df["movie_idx"].nunique()),
            mf_dim=params["mf_dim"],
            mlp_dims=params["mlp_dims"],
            dropout=params["dropout"],
        ).to(self.device)
        criterion = nn.SmoothL1Loss(beta=0.5)
        optimizer = torch.optim.AdamW(model.parameters(), lr=params["lr"], weight_decay=1e-4)
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=1, min_lr=1e-6)

        best_rmse = float("inf")
        best_state = None
        history = []
        no_improve = 0

        for epoch in range(1, params["epochs"] + 1):
            model.train()
            train_obj_sum = 0.0
            train_sqerr_sum = 0.0
            for users, items, ratings in train_loader:
                users = users.to(self.device)
                items = items.to(self.device)
                ratings = ratings.to(self.device)

                optimizer.zero_grad()
                preds = model(users, items)
                loss = criterion(preds, ratings)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
                optimizer.step()

                train_obj_sum += loss.item() * users.size(0)
                train_sqerr_sum += torch.square(preds - ratings).sum().item()

            train_obj = train_obj_sum / len(train_ds)
            train_mse = train_sqerr_sum / len(train_ds)

            model.eval()
            val_obj_sum = 0.0
            val_sqerr_sum = 0.0
            val_mae_sum = 0.0
            with torch.no_grad():
                for users, items, ratings in val_loader:
                    users = users.to(self.device)
                    items = items.to(self.device)
                    ratings = ratings.to(self.device)
                    preds = model(users, items)
                    loss = criterion(preds, ratings)
                    val_obj_sum += loss.item() * users.size(0)
                    val_sqerr_sum += torch.square(preds - ratings).sum().item()
                    val_mae_sum += torch.abs(preds - ratings).sum().item()

            val_obj = val_obj_sum / len(val_ds)
            val_mse = val_sqerr_sum / len(val_ds)
            val_rmse = float(np.sqrt(val_mse))
            val_mae = val_mae_sum / len(val_ds)
            scheduler.step(val_obj)

            history.append(
                {
                    "epoch": epoch,
                    "train_obj": float(train_obj),
                    "train_mse": float(train_mse),
                    "val_obj": float(val_obj),
                    "val_rmse": val_rmse,
                    "val_mae": float(val_mae),
                }
            )

            if val_rmse < best_rmse:
                best_rmse = val_rmse
                best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
                no_improve = 0
            else:
                no_improve += 1

            if no_improve >= 2:
                break

        if best_state is None:
            best_state = model.state_dict()

        model_path = candidate_dir / "NCF_model_pytorch.pth"
        encoder_path = candidate_dir / "NCF_encoders.pkl"
        meta_path = candidate_dir / "NCF_meta.json"
        history_path = candidate_dir / "NCF_train_history.json"

        torch.save(best_state, model_path)
        with encoder_path.open("wb") as f:
            pickle.dump({"user_encoder": user_encoder, "movie_encoder": movie_encoder}, f)

        summary = {
            "model_id": params["model_id"],
            "name": f"NCF {params['model_id']}",
            "version": "v1.0",
            "model_path": str(model_path),
            "encoder_path": str(encoder_path),
            "artifact_dir": str(candidate_dir),
            "mf_dim": params["mf_dim"],
            "mlp_dims": list(params["mlp_dims"]),
            "dropout": params["dropout"],
            "lr": params["lr"],
            "epochs": params["epochs"],
            "best_val_rmse": best_rmse,
            # Keep backward-compatible field name for old readers.
            "val_rmse": best_rmse,
            "created_at": datetime.utcnow().isoformat(),
        }
        with meta_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        with history_path.open("w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

        summary["meta_path"] = str(meta_path)
        summary["history_path"] = str(history_path)
        return summary


training_service = TrainingService()


async def train_model():
    return await training_service.start_auto_tune()
