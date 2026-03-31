from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.api.schemas import TaskCreate, TaskResponse, TaskStatusResponse
from app.services.task_service import TaskService
from app.core.redis_client import redis_client, get_sync_redis_client
from rq import Queue
import uuid
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
        task_data: TaskCreate,
        db: AsyncSession = Depends(get_db)
):
    task_id = str(uuid.uuid4())

    try:
        task = await TaskService.create_task(
            db,
            task_id=task_id,
            task_type=task_data.task_type,
            params=task_data.params
        )

        sync_redis = get_sync_redis_client()
        queue = Queue("tasks", connection=sync_redis)

        queue.enqueue(
            f"app.workers.tasks.{task_data.task_type}",
            task_id=task_id,
            params=task_data.params,
            job_id=task_id,
            result_ttl=3600,
            failure_ttl=3600
        )

        await TaskService.update_task_status(db, task_id, "queued")

        task = await TaskService.get_task(db, task_id)

        logger.info(f"Task {task_id} created and queued")

        return TaskResponse(
            id=task.id,
            status=task.status,
            task_type=task.task_type,
            params=task.params,
            created_at=task.created_at
        )
    except Exception as e:
        logger.error(f"Failed to create task: {e}")
        await TaskService.update_task_status(db, task_id, "failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to create task: {str(e)}")


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(
        task_id: str,
        db: AsyncSession = Depends(get_db)
):
    task = await TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    queue_position = None
    if task.status in ["pending", "queued"]:
        try:
            sync_redis = get_sync_redis_client()
            queue = Queue("tasks", connection=sync_redis)
            job = queue.fetch_job(task_id)
            if job:
                queue_position = job.get_position()
        except Exception as e:
            logger.debug(f"Error getting queue position: {e}")

    return TaskStatusResponse(
        id=task.id,
        status=task.status,
        result=task.result,
        error=task.error,
        queue_position=queue_position
    )


@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import select
    from app.models.task import TaskModel

    result = await db.execute(
        select(TaskModel)
        .order_by(TaskModel.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    tasks = result.scalars().all()

    return [
        TaskResponse(
            id=task.id,
            status=task.status,
            task_type=task.task_type,
            params=task.params,
            result=task.result,
            error=task.error,
            created_at=task.created_at,
            started_at=task.started_at,
            completed_at=task.completed_at
        )
        for task in tasks
    ]