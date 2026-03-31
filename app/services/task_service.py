from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.task import TaskModel
from datetime import datetime
from typing import Optional


class TaskService:
    @staticmethod
    async def create_task(
            db: AsyncSession,
            task_id: str,
            task_type: str,
            params: dict
    ) -> TaskModel:
        task = TaskModel(
            id=task_id,
            status="pending",
            task_type=task_type,
            params=params
        )
        db.add(task)
        await db.commit()
        await db.refresh(task)
        return task

    @staticmethod
    async def get_task(
            db: AsyncSession,
            task_id: str
    ) -> Optional[TaskModel]:
        result = await db.execute(
            select(TaskModel).where(TaskModel.id == task_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def update_task_status(
            db: AsyncSession,
            task_id: str,
            status: str,
            result: dict = None,
            error: str = None
    ):
        task = await TaskService.get_task(db, task_id)
        if task:
            task.status = status
            if result:
                task.result = result
            if error:
                task.error = error
            if status == "processing" and not task.started_at:
                task.started_at = datetime.utcnow()
            if status in ["completed", "failed"]:
                task.completed_at = datetime.utcnow()
            await db.commit()