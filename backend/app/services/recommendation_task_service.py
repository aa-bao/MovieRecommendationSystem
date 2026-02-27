"""
推荐任务管理服务。
处理推荐任务的创建、执行、状态跟踪。
"""
import asyncio
from typing import Dict, Any
from enum import Enum
from datetime import datetime
from pydantic import BaseModel

from app.core.recommendation import ModelSelector
from app.services.recommendation.offline_recommendation import OfflineRecommendationService


class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class RecommendationTask(BaseModel):
    """推荐任务模型"""
    task_id: str
    model_type: str
    status: TaskStatus = TaskStatus.PENDING
    start_time: datetime = None
    end_time: datetime = None
    progress: int = 0
    total_users: int = 0
    processed_users: int = 0
    error_message: str = None


class RecommendationTaskService:
    """推荐任务管理服务"""

    def __init__(self):
        self.tasks: Dict[str, RecommendationTask] = {}
        self.current_task_id: str = None
        self.offline_service = OfflineRecommendationService()

    async def create_task(self, model_type: str = None) -> str:
        """创建新的推荐任务"""
        task_id = f"rec_task_{datetime.now().timestamp()}"

        if model_type is None:
            from app.config import settings
            model_type = settings.recommendations.default_model

        self.tasks[task_id] = RecommendationTask(
            task_id=task_id,
            model_type=model_type,
            status=TaskStatus.PENDING,
            start_time=datetime.now()
        )

        return task_id

    async def run_task(self, task_id: str) -> None:
        """执行推荐任务"""
        if task_id not in self.tasks:
            raise ValueError(f"任务 {task_id} 不存在")

        task = self.tasks[task_id]
        task.status = TaskStatus.RUNNING
        self.current_task_id = task_id

        try:
            # 执行离线推荐
            result = await self.offline_service.run(
                top_n=10,
                model_version=task.model_type
            )

            task.status = TaskStatus.COMPLETED
            task.end_time = datetime.now()
            task.progress = 100
            task.total_users = result.get('users_count', 0)
            task.processed_users = result.get('users_count', 0)

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.end_time = datetime.now()

        finally:
            self.current_task_id = None

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        if task_id not in self.tasks:
            raise ValueError(f"任务 {task_id} 不存在")

        task = self.tasks[task_id]
        return task.model_dump()

    async def get_current_task(self) -> Dict[str, Any]:
        """获取当前运行的任务"""
        if self.current_task_id and self.current_task_id in self.tasks:
            return await self.get_task_status(self.current_task_id)
        return None

    async def list_tasks(self, limit: int = 10) -> Dict[str, Any]:
        """列出任务历史"""
        sorted_tasks = sorted(
            self.tasks.values(),
            key=lambda x: x.start_time,
            reverse=True
        )[:limit]

        return {
            "total": len(self.tasks),
            "tasks": [task.model_dump() for task in sorted_tasks]
        }