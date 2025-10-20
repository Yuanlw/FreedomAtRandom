from typing import Any, Optional
from fastapi import FastAPI
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from redis import asyncio as aioredis
from app.core.config import settings

async def init_cache(app: FastAPI) -> None:
    """Initialize cache system."""
    redis = aioredis.from_url(
        f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
        encoding="utf8",
        decode_responses=True
    )
    FastAPICache.init(RedisBackend(redis), prefix="freedom_cache")

def get_cache_key(
    func_name: str,
    namespace: Optional[str] = None,
    **kwargs: Any
) -> str:
    """Generate cache key based on function name and parameters."""
    key_parts = [func_name]
    if namespace:
        key_parts.append(namespace)
    
    # Sort kwargs by key to ensure consistent key generation
    sorted_kwargs = sorted(kwargs.items())
    for k, v in sorted_kwargs:
        key_parts.append(f"{k}:{v}")
    
    return ":".join(key_parts)

def restaurant_cache(
    *,
    expire: int = 3600,  # 默认1小时
    namespace: Optional[str] = None
):
    """Cache decorator for restaurant-related functions."""
    def decorator(func):
        @cache(
            expire=expire,
            namespace=namespace,
            key_builder=lambda *args, **kwargs: get_cache_key(
                func.__name__,
                namespace,
                **kwargs
            )
        )
        async def wrapper(*args, **kwargs):
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def clear_restaurant_cache(restaurant_id: int) -> None:
    """Clear all caches related to a specific restaurant."""
    # 实现缓存清理逻辑
    pass

def clear_user_cache(user_id: int) -> None:
    """Clear all caches related to a specific user."""
    # 实现缓存清理逻辑
    pass

def clear_recommendation_cache(user_id: int) -> None:
    """Clear recommendation caches for a specific user."""
    # 实现缓存清理逻辑
    pass 