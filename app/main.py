from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.api.v1 import tasks
from app.core.config import get_settings
from app.core.redis_client import redis_client
from app.core.database import engine
from app.models.task import Base

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # запуск сервиса
    print("Starting up...")
    await redis_client.connect()

    # создаем таблицы в БД
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # выключение
    print("Shutting down...")
    await redis_client.disconnect()
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    debug=settings.debug,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# регистрируем роутеры
app.include_router(tasks.router, prefix="/api/v1")

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    # проверка Redis
    try:
        redis = await redis_client.get_client()
        await redis.ping()
        redis_status = "ok"
    except:
        redis_status = "error"

    return {
        "status": "healthy",
        "redis": redis_status,
        "database": "ok"
    }