from PIL import Image
import requests
from io import BytesIO
import logging
import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.models.task import TaskModel
from app.core.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()
sync_db_url = settings.database_url.replace('postgresql+asyncpg', 'postgresql')
engine = create_engine(sync_db_url)
SessionLocal = sessionmaker(bind=engine)


def resize_image(task_id: str, params: dict):
    db = None
    try:
        logger.info(f"Starting task {task_id}")

        db = SessionLocal()
        update_task_status(db, task_id, "processing")

        url = params.get("url")
        width = params.get("width")
        height = params.get("height")

        if not all([url, width, height]):
            raise ValueError("Missing required params")

        logger.info(f"Downloading image from {url}")

        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        img = Image.open(BytesIO(response.content))
        original_size = img.size
        img.thumbnail((width, height), Image.Resampling.LANCZOS)

        filename = f"{task_id}_{width}x{height}.jpg"
        filepath = os.path.join("/app/uploads", filename)

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        img.save(filepath, "JPEG", quality=85)

        result = {
            "original_size": original_size,
            "new_size": img.size,
            "saved_to": f"/uploads/{filename}",
            "url": f"http://localhost:8000/uploads/{filename}",
            "message": f"Image resized from {original_size} to {img.size}"
        }

        update_task_status(db, task_id, "completed", result=result)

        logger.info(f"Task {task_id} completed, saved to {filepath}")
        return result

    except Exception as e:
        error_msg = f"Task {task_id} failed: {str(e)}"
        logger.error(error_msg)

        if db:
            update_task_status(db, task_id, "failed", error=str(e))

        raise

    finally:
        if db:
            db.close()


def update_task_status(db, task_id: str, status: str, result: dict = None, error: str = None):
    try:
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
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

            db.commit()
            logger.debug(f"Updated task {task_id} status to {status}")
    except Exception as e:
        logger.error(f"Failed to update task {task_id}: {e}")
        db.rollback()
        raise


# пример другиз задач
def send_email(task_id: str, params: dict):
    db = SessionLocal()
    try:
        update_task_status(db, task_id, "processing")
        update_task_status(db, task_id, "completed", result={"message": "Email sent"})
        return {"status": "email_sent"}
    finally:
        db.close()


def generate_report(task_id: str, params: dict):
    db = SessionLocal()
    try:
        update_task_status(db, task_id, "processing")
        update_task_status(db, task_id, "completed", result={"message": "Report generated"})
        return {"status": "report_generated"}
    finally:
        db.close()