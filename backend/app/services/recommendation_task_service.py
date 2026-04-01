"""
推荐任务管理服务。
处理推荐任务的创建、执行、状态跟踪。
"""
import asyncio
from typing import Dict, Any, Optional
from enum import Enum
from datetime import datetime
from pydantic import BaseModel

from app.core.recommendation import ModelSelector
from app.services.recommendation.offline_recommendation import OfflineRecommendationService
from app.db.session import async_session_factory
from app.models.recommendation_task import RecommendationTask as DBRecommendationTask, TaskStatus
from sqlalchemy import select, update


class RecommendationTask(BaseModel):
    """推荐任务模型"""
    task_id: str
    model_type: str
    status: str = "pending"
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    progress: int = 0
    total_users: int = 0
    processed_users: int = 0
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @classmethod
    def from_db(cls, db_task: DBRecommendationTask):
        """从数据库模型转换为 Pydantic 模型"""
        return cls(
            task_id=db_task.task_id,
            model_type=db_task.model_type,
            status=db_task.status.value.lower(),  # 转换为小写
            start_time=db_task.start_time,
            end_time=db_task.end_time,
            progress=db_task.progress,
            total_users=db_task.total_users,
            processed_users=db_task.processed_users,
            error_message=db_task.error_message,
            created_at=db_task.created_at,
            updated_at=db_task.updated_at
        )


class RecommendationTaskService:
    """推荐任务管理服务"""

    def __init__(self):
        self.current_task_id: str = None
        self.offline_service = OfflineRecommendationService()

    async def create_task(self, model_type: str = None) -> str:
        """创建新的推荐任务"""
        task_id = f"rec_task_{datetime.now().timestamp()}"

        if model_type is None:
            from app.config import settings
            model_type = settings.recommendations.default_model

        # 保存到数据库
        async with async_session_factory() as session:
            db_task = DBRecommendationTask(
                task_id=task_id,
                model_type=model_type,
                status=TaskStatus.PENDING,
                start_time=datetime.now()
            )
            session.add(db_task)
            await session.commit()
            await session.refresh(db_task)

        return task_id

    async def run_task(self, task_id: str) -> None:
        """执行推荐任务"""
        # 从数据库获取任务
        async with async_session_factory() as session:
            result = await session.execute(
                select(DBRecommendationTask).where(DBRecommendationTask.task_id == task_id)
            )
            db_task = result.scalar_one_or_none()

            if db_task is None:
                raise ValueError(f"任务 {task_id} 不存在")

            # 更新任务状态为运行中
            db_task.status = TaskStatus.RUNNING
            self.current_task_id = task_id
            await session.commit()
            await session.refresh(db_task)

        try:
            # 执行离线推荐
            result = await self.offline_service.run(
                top_n=10,
                model_version=db_task.model_type
            )

            # 更新任务状态为完成
            async with async_session_factory() as session:
                await session.execute(
                    update(DBRecommendationTask)
                    .where(DBRecommendationTask.task_id == task_id)
                    .values(
                        status=TaskStatus.COMPLETED,
                        end_time=datetime.now(),
                        progress=100,
                        total_users=result.get('users_count', 0),
                        processed_users=result.get('users_count', 0)
                    )
                )
                await session.commit()

        except Exception as e:
            # 更新任务状态为失败
            async with async_session_factory() as session:
                await session.execute(
                    update(DBRecommendationTask)
                    .where(DBRecommendationTask.task_id == task_id)
                    .values(
                        status=TaskStatus.FAILED,
                        error_message=str(e),
                        end_time=datetime.now()
                    )
                )
                await session.commit()

        finally:
            self.current_task_id = None

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        async with async_session_factory() as session:
            result = await session.execute(
                select(DBRecommendationTask).where(DBRecommendationTask.task_id == task_id)
            )
            db_task = result.scalar_one_or_none()

            if db_task is None:
                raise ValueError(f"任务 {task_id} 不存在")

            return RecommendationTask.from_db(db_task).model_dump()

    async def get_current_task(self) -> Dict[str, Any]:
        """获取当前运行的任务"""
        async with async_session_factory() as session:
            result = await session.execute(
                select(DBRecommendationTask)
                .where(DBRecommendationTask.status == TaskStatus.RUNNING)
                .order_by(DBRecommendationTask.start_time.desc())
            )
            db_task = result.scalar_one_or_none()

            if db_task:
                return RecommendationTask.from_db(db_task).model_dump()
            return None

    async def list_tasks(self, limit: int = 10) -> Dict[str, Any]:
        """列出任务历史"""
        async with async_session_factory() as session:
            # 获取总数量
            count_result = await session.execute(
                select(DBRecommendationTask)
            )
            total = len(count_result.scalars().all())

            # 获取任务列表
            result = await session.execute(
                select(DBRecommendationTask)
                .order_by(DBRecommendationTask.start_time.desc())
                .limit(limit)
            )
            db_tasks = result.scalars().all()

            tasks = [RecommendationTask.from_db(task).model_dump() for task in db_tasks]

            return {
                "total": total,
                "tasks": tasks
            }