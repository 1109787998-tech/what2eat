import json
import httpx

from redis.asyncio import Redis
from src.weather.service import fetch_weather


# ===== 01 设置缓存有效期 =====
CACHE_TTL = 60


# ===== 02 定义带缓存的天气查询函数 =====
async def fetch_weather_with_cache(
    client: httpx.AsyncClient,
    redis: Redis,
    city: str
) -> dict[str, str] | None:

    # ===== 03 定义缓存键 =====
    cache_key = f"weather:{city}"

    # ===== 04 尝试读取缓存 =====
    cached = await redis.get(cache_key)

    if cached:
        return json.loads(cached)

    # ===== 05 缓存未命中，调用天气业务函数 =====
    data = await fetch_weather(client, city)

    if data is None:
        return None

    # ===== 06 将天气数据写入 Redis =====
    await redis.set(cache_key, json.dumps(data), ex=CACHE_TTL)

    # ===== 07 返回天气数据 =====
    return data