"""
推荐模型管理 API 路由。
仅管理员可访问。
"""
from typing import List, Dict
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_admin
from app.config import settings
from app.core.recommendation import ModelSelector
from app.services.recommendation_task_service import RecommendationTaskService
from app.schemas.recommendation import (
    ModelInfo,
    ModelStatus,
    RecommendationTaskResponse,
    TaskStatus
)


router = APIRouter()

# 单例实例
task_service = RecommendationTaskService()


@router.get("/models")
async def get_available_models(
    current_admin: 'User' = Depends(get_current_admin)
):
    """
    获取所有可用的推荐模型列表。
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Model options from settings: {settings.recommendations.model_options}")

    models = []
    for model_type in settings.recommendations.model_options:
        info = ModelSelector.get_model_info(model_type)
        status = ModelSelector.validate_model_file(model_type)
        logger.info(f"Adding model: {model_type}")
        models.append({
            "type": model_type,
            "name": info["name"],
            "description": info["description"],
            "version": info["version"],
            "status": status,
            "is_default": model_type == settings.recommendations.default_model
        })

    logger.info(f"Returning models: {[m['type'] for m in models]}")
    return {
        "models": models,
        "current_model": settings.recommendations.default_model
    }


@router.put("/models/{model_type}/activate")
async def activate_model(
    model_type: str,
    current_admin: 'User' = Depends(get_current_admin)
):
    """
    激活指定的推荐模型。

    Args:
        model_type: 模型类型 (svd/ncf/ncf_optimized/stacking)
    """
    if model_type not in settings.recommendations.model_options:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的模型类型"
        )

    # 验证模型文件是否存在
    status = ModelSelector.validate_model_file(model_type)
    if not status["all_files_exist"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"模型文件不完整: 模型文件{'存在' if status['model_file'] else '缺失'}, "
                  f"编码器文件{'存在' if status['encoder_file'] else '缺失'}"
        )

    # 更新配置
    settings.recommendations.default_model = model_type

    # 重新初始化推荐引擎
    try:
        engine = ModelSelector.get_engine(model_type)
        await engine.initialize()

        return {
            "message": f"模型 {model_type} 激活成功",
            "data": {
                "model_type": model_type,
                "status": "activated"
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"模型初始化失败: {str(e)}"
        )


@router.post("/tasks/trigger")
async def trigger_recommendation_task(
    model_type: str = None,
    current_admin: 'User' = Depends(get_current_admin)
):
    """
    触发推荐任务。

    Args:
        model_type: 可选，指定使用的模型类型
    """
    if model_type is None:
        model_type = settings.recommendations.default_model

    if model_type not in settings.recommendations.model_options:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的模型类型"
        )

    # 检查是否有任务正在运行
    current_task = await task_service.get_current_task()
    if current_task and current_task["status"] == "running":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="有推荐任务正在运行中"
        )

    # 创建并启动任务
    task_id = await task_service.create_task(model_type)
    asyncio.create_task(task_service.run_task(task_id))

    return {
        "message": "推荐任务已启动",
        "data": {
            "task_id": task_id,
            "model_type": model_type
        }
    }


@router.get("/tasks/{task_id}/status")
async def get_task_status(
    task_id: str,
    current_admin: 'User' = Depends(get_current_admin)
):
    """
    获取任务状态。
    """
    try:
        status = await task_service.get_task_status(task_id)
        return {
            "data": status
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )


@router.get("/tasks/current")
async def get_current_task_status(
    current_admin: 'User' = Depends(get_current_admin)
):
    """
    获取当前运行任务的状态。
    """
    task = await task_service.get_current_task()

    if task:
        return {
            "data": task
        }

    return {
        "data": None
    }


@router.get("/tasks/history")
async def get_task_history(
    limit: int = 10,
    current_admin: 'User' = Depends(get_current_admin)
):
    """
    获取任务历史记录。
    """
    return await task_service.list_tasks(limit=limit)
