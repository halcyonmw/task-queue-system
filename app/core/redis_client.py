import redis.asyncio as aioredis
import redis
from app.core.config import get_settings
from typing import Optional

settings = get_settings()

class RedisClient:

    def __init__(self):
        self.async_client: Optional[aioredis.Redis] = None

    async def connect(self):
        self.async_client = await aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        return self.async_client

    async def disconnect(self):
        if self.async_client:
            await self.async_client.close()

    async def get_client(self):
        if not self.async_client:
            await self.connect()
        return self.async_client


def get_sync_redis_client():
    return redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        decode_responses=True
    )


redis_client = RedisClient()