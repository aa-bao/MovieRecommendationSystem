from __future__ import annotations

import asyncio
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import select, update

from app.db.session import async_session_factory
from app.models.recommendation_task import RecommendationTask as DBRecommendationTask, TaskStatus
from app.services.recommendation.offline_recommendation import OfflineRecommendationService


class RecommendationTaskService:
    def __init__(self):
        self.current_task_id: Optional[str] = None
        self.offline_service = OfflineRecommendationService()

    async def create_task(self, model_type: str) -> str:
        task_id = f"rec_task_{uuid.uuid4().hex[:12]}"
        async with async_session_factory() as session:
            session.add(
                DBRecommendationTask(
                    task_id=task_id,
                    model_type=model_type,
                    status=TaskStatus.PENDING,
                    start_time=datetime.utcnow(),
                    progress=0,
                    total_users=0,
                    processed_users=0,
                )
            )
            await session.commit()
        return task_id

    async def trigger_task(self, model_type: str, top_n: int = 10, hot_fill: bool = True) -> str:
        task_id = await self.create_task(model_type)
        asyncio.create_task(self.run_task(task_id, top_n=top_n, model_version=model_type, hot_fill=hot_fill))
        return task_id

    async def run_task(self, task_id: str, top_n: int = 10, model_version: Optional[str] = None, hot_fill: bool = True) -> None:
        async with async_session_factory() as session:
            result = await session.execute(select(DBRecommendationTask).where(DBRecommendationTask.task_id == task_id))
            db_task = result.scalars().first()
            if db_task is None:
                raise ValueError(f"Task {task_id} not found")
            db_task.status = TaskStatus.RUNNING
            db_task.start_time = db_task.start_time or datetime.utcnow()
            db_task.updated_at = datetime.utcnow()
            self.current_task_id = task_id
            await session.commit()

        try:
            async def _progress_cb(processed: int, total: int):
                if total > 0:
                    raw = int((processed / total) * 100)
                    progress = 100 if processed >= total else (1 if processed > 0 and raw == 0 else raw)
                else:
                    progress = 0
                async with async_session_factory() as session:
                    await session.execute(
                        update(DBRecommendationTask)
                        .where(DBRecommendationTask.task_id == task_id)
                        .values(
                            status=TaskStatus.RUNNING,
                            progress=progress,
                            total_users=total,
                            processed_users=processed,
                            updated_at=datetime.utcnow(),
                        )
                    )
                    await session.commit()

            result = await self.offline_service.run(
                top_n=top_n,
                model_version=model_version or db_task.model_type,
                hot_fill=hot_fill,
                batch_size=200,
                progress_every=10,
                progress_callback=_progress_cb,
            )
            async with async_session_factory() as session:
                await session.execute(
                    update(DBRecommendationTask)
                    .where(DBRecommendationTask.task_id == task_id)
                    .values(
                        status=TaskStatus.COMPLETED,
                        end_time=datetime.utcnow(),
                        progress=100,
                        total_users=int(result.get("users_count", 0)),
                        processed_users=int(result.get("users_count", 0)),
                        error_message=None,
                        updated_at=datetime.utcnow(),
                    )
                )
                await session.commit()
        except Exception as exc:
            async with async_session_factory() as session:
                await session.execute(
                    update(DBRecommendationTask)
                    .where(DBRecommendationTask.task_id == task_id)
                    .values(
                        status=TaskStatus.FAILED,
                        end_time=datetime.utcnow(),
                        error_message=str(exc),
                        updated_at=datetime.utcnow(),
                    )
                )
                await session.commit()
            # Avoid unhandled task exception noise in fire-and-forget background tasks.
            print(f"[RecommendationTaskService] task {task_id} failed: {exc}")
        finally:
            self.current_task_id = None

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        async with async_session_factory() as session:
            result = await session.execute(select(DBRecommendationTask).where(DBRecommendationTask.task_id == task_id))
            db_task = result.scalars().first()
            if db_task is None:
                raise ValueError(f"Task {task_id} not found")
            return {
                "task_id": db_task.task_id,
                "model_type": db_task.model_type,
                "status": db_task.status.value.lower(),
                "start_time": db_task.start_time.isoformat() if db_task.start_time else None,
                "end_time": db_task.end_time.isoformat() if db_task.end_time else None,
                "progress": db_task.progress,
                "total_users": db_task.total_users,
                "processed_users": db_task.processed_users,
                "error_message": db_task.error_message,
                "created_at": db_task.created_at.isoformat() if db_task.created_at else None,
                "updated_at": db_task.updated_at.isoformat() if db_task.updated_at else None,
            }

    async def get_current_task(self) -> Optional[Dict[str, Any]]:
        async with async_session_factory() as session:
            result = await session.execute(
                select(DBRecommendationTask)
                .where(
                    DBRecommendationTask.status == TaskStatus.RUNNING,
                    DBRecommendationTask.task_id.like("rec_task_%"),
                )
                .order_by(DBRecommendationTask.start_time.desc())
                .limit(1)
            )
            db_task = result.scalars().first()
            if not db_task:
                return None
            return await self.get_task_status(db_task.task_id)

    async def list_tasks(self, limit: int = 10) -> Dict[str, Any]:
        async with async_session_factory() as session:
            total = (await session.execute(select(DBRecommendationTask))).scalars().all()
            result = await session.execute(
                select(DBRecommendationTask).order_by(DBRecommendationTask.start_time.desc()).limit(limit)
            )
            tasks = result.scalars().all()
            return {
                "total": len(total),
                "tasks": [
                    {
                        "task_id": task.task_id,
                        "model_type": task.model_type,
                        "status": task.status.value.lower(),
                        "start_time": task.start_time.isoformat() if task.start_time else None,
                        "end_time": task.end_time.isoformat() if task.end_time else None,
                        "progress": task.progress,
                        "total_users": task.total_users,
                        "processed_users": task.processed_users,
                        "error_message": task.error_message,
                        "created_at": task.created_at.isoformat() if task.created_at else None,
                        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
                    }
                    for task in tasks
                ],
            }


recommendation_task_service = RecommendationTaskService()
