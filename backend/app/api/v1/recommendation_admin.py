from __future__ import annotations
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.deps import get_current_admin
from app.config import settings
from app.core.recommendation import ModelSelector
from app.services.recommendation_task_service import recommendation_task_service
from app.services.training_service import training_service


router = APIRouter()


class InferenceRequest(BaseModel):
    model_type: str = Field(default="active", description="Model id, e.g. active/svd/stacking_ensemble_v3/ncf/ncf_best")
    top_n: int = Field(default=10, ge=1, le=20, description="Recommendation count")

class RebuildRequest(BaseModel):
    model_type: Optional[str] = Field(default="active")
    top_n: int = Field(default=10, ge=1, le=20)


@router.get("/models")
async def get_available_models(current_admin=Depends(get_current_admin)):
    models = training_service.list_available_models()
    default_model_id = training_service.normalize_model_id(settings.recommendations.default_model)
    active_model = training_service.get_active_model() or {"model_id": default_model_id}
    best_candidate = training_service.get_best_candidate()
    return {
        "models": models,
        "active_model": active_model,
        "current_model": active_model.get("model_id", default_model_id),
        "best_candidate": best_candidate,
    }


@router.put("/models/{model_type}/activate")
async def activate_model(model_type: str, current_admin=Depends(get_current_admin)):
    model_type = training_service.normalize_model_id(model_type)
    model_info = training_service._resolve_record(model_type) if hasattr(training_service, "_resolve_record") else None
    if model_info is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported model type")

    validation = training_service.validate_model_files(model_type)
    if not validation["all_files_exist"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Model files are incomplete")

    legacy_model_type = "stacking" if model_type == "stacking_ensemble_v3" else model_type
    if legacy_model_type in settings.recommendations.model_options:
        settings.recommendations.default_model = legacy_model_type
        engine = ModelSelector.get_engine(legacy_model_type)
        await engine.initialize()

    active = training_service.set_active_model(model_type)
    return {"message": "Model activated", "data": {"model_type": model_type, "active_model": active}}


@router.delete("/models/{model_type}")
async def delete_model(model_type: str, current_admin=Depends(get_current_admin)):
    try:
        result = training_service.delete_model(model_type)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return {"message": "Model deleted", "data": result}


@router.post("/training/auto-tune")
async def trigger_auto_tune(current_admin=Depends(get_current_admin)):
    task_id = await training_service.start_auto_tune()
    return {"message": "Auto-tune started", "data": {"task_id": task_id}}


@router.get("/training/tasks/{task_id}")
async def get_auto_tune_task(task_id: str, current_admin=Depends(get_current_admin)):
    try:
        return {"data": await training_service.get_task_status(task_id)}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/training/best-candidate")
async def get_best_candidate(current_admin=Depends(get_current_admin)):
    candidate = training_service.get_best_candidate()
    return {"data": candidate}


@router.post("/infer")
async def infer_recommendations(payload: InferenceRequest, current_admin=Depends(get_current_admin)):
    model_type = payload.model_type or "active"
    if model_type != "active" and not training_service.validate_model_files(model_type)["all_files_exist"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Selected model files are incomplete")

    task_id = await recommendation_task_service.trigger_task(model_type, top_n=payload.top_n, hot_fill=True)
    return {"message": "Inference started", "data": {"task_id": task_id, "model_type": model_type, "top_n": payload.top_n}}


@router.post("/rebuild-offline")
async def rebuild_offline(
    payload: RebuildRequest,
    current_admin=Depends(get_current_admin),
):
    selected_model = payload.model_type or "active"
    if selected_model != "active" and not training_service.validate_model_files(selected_model)["all_files_exist"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Selected model files are incomplete")

    task_id = await recommendation_task_service.trigger_task(selected_model, top_n=payload.top_n, hot_fill=True)
    return {
        "message": "Offline rebuild started",
        "data": {"task_id": task_id, "model_type": selected_model, "top_n": payload.top_n},
    }


@router.get("/tasks/{task_id}/status")
async def get_task_status(task_id: str, current_admin=Depends(get_current_admin)):
    try:
        return {"data": await recommendation_task_service.get_task_status(task_id)}
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/tasks/current")
async def get_current_task_status(current_admin=Depends(get_current_admin)):
    return {"data": await recommendation_task_service.get_current_task()}


@router.get("/tasks/history")
async def get_task_history(limit: int = 10, current_admin=Depends(get_current_admin)):
    return await recommendation_task_service.list_tasks(limit=limit)
