# ===== 00 导入功能模块 =====
# 第三方库提供的异步 Redis 客户端类
from redis.asyncio import Redis
# 自己定义的工程配置类
from src.core.config import Settings
# 创建配置实例，获取 Redis 连接参数
settings = Settings()

# 告诉 IDE 和类型检查工具该对象的预期类型
from typing import cast
# 提供当前请求信息，提供请求头，请求地址，状态数据
from fastapi import Request

# ===== 01 创建认证 Redis 客户端 =====
def create_auth_redis() -> Redis:
    return Redis.from_url(
        settings.auth_redis_url,
        decode_responses = True,
        max_connections = 20
    )

# ===== 02 创建认证 Redis 缓存客户端 =====
def create_cache_redis() -> Redis:
    return Redis.from_url(
        settings.cache_redis_url,
        decode_responses = True,
        max_connections = 20
    )

# ===== 03 提供认证 Redis 客户端实例 =====
async def get_auth_redis(request: Request
) -> Redis:
    return cast(Redis,request.state.auth_redis)

# ===== 04 提供缓存 Redis 客户端实例” =====
async def get_cache_redis(request: Request
) -> Redis:
    return cast(Redis,request.state.cache_redis)

