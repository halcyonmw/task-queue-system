from sqlalchemy import Column, String, DateTime, Integer, JSON, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True)  # UUID
    status = Column(String(20), nullable=False, default="pending")  # pending, queued, processing, completed, failed
    task_type = Column(String(50), nullable=False)  # resize_image, send_email, etc
    params = Column(JSON, nullable=False)  # параметры задачи
    result = Column(JSON, nullable=True)  # результат выполнения
    error = Column(String(500), nullable=True)  # ошибка если есть
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index('idx_status', 'status'),
        Index('idx_created_at', 'created_at'),
    )