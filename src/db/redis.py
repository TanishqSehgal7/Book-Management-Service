# Old: import aioredis
# New:
from redis import asyncio as aioredis

from src.config import Config

redis_host = ""
redis_port = 0
try:
    import os
    if os.environ.get("DOCKER").lower() == "true":
        redis_host = Config.DOCKER_REDIS_HOST
        redis_port = Config.DOCKER_REDIS_PORT
    else:
        redis_host = Config.REDIS_HOST
        redis_port = Config.REDIS_PORT
except Exception as e:
    print(f"Error determining Redis host: {e}")
    redis_host = "localhost"  # Fallback to default if error occurs

token_blocklist = aioredis.StrictRedis(
    host = redis_host,
    port = redis_port,
    db = 0
)

JTI_EXPIRY = 3600  # Expiry time for JTI in seconds (1 hour)

async def add_jti_to_blocklist(jti: str, expiry: int):
    await token_blocklist.set(
        name = jti, 
        ex = expiry, 
        value="blocklisted"
    )

async def token_in_blocklist(jti: str) -> bool:
    jti = await token_blocklist.get(name=jti)
    return jti is not None