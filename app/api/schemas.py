from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any, Literal
from uuid import uuid4


class TaskCreate(BaseModel):
    task_type: Literal["resize_image", "send_email", "generate_report"]
    params: dict


class TaskResponse(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    status: str
    task_type: str
    params: dict
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class TaskStatusResponse(BaseModel):
    id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None
    queue_position: Optional[int] = None