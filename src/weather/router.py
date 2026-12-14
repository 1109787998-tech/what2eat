# ===== 01 导入功能模块 =====
from fastapi import APIRouter, Depends, Query, HTTPException
from httpx import AsyncClient
from redis.asyncio import Redis

# 获取客户端实例的依赖函数
from src.core.redis_db import get_cache_redis
from src.weather.dependencies import get_http_client

# 响应数据模型
from src.weather.schemas import WeatherResponse

# 天气查询业务函数
from src.weather.service import fetch_weather
from src.weather.cache_weather import fetch_weather_with_cache

# ===== 02 创建天气路由实例 =====
router = APIRouter(
    prefix="/weather",
    tags=["Weather"]
)
# ===== 03 普通天气查询 =====
@router.get(
    "",
    response_model=WeatherResponse,
    summary="查询城市天气"
)
async def weather(
    #带参查询函数 
    city: str = Query(..., description="城市名称，例如成都"),
    client: AsyncClient = Depends(get_http_client)
) -> dict[str, str]:
    
    data = await fetch_weather(client, city)

    if data is None:
        raise HTTPException(
            status_code=404,
            detail="未找到天气数据"
        )

    return data

# ===== 04 缓存查询接口 =====
@router.get(
    "/cached",
    response_model=WeatherResponse,
    summary="查询城市天气（带缓存）"
)
async def weather_cached(
    city: str = Query(..., description="城市名称，例如成都"),
    client: AsyncClient = Depends(get_http_client),
    redis: Redis = Depends(get_cache_redis)
) -> dict[str, str]:

    # 调用缓存业务函数
    data = await fetch_weather_with_cache(client, redis, city)

    # 查询不到天气数据时，返回404异常
    if data is None:
        raise HTTPException(
            status_code=404,
            detail="未找到天气数据"
        )

    # 返回天气数据
    return data