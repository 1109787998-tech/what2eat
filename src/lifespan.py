# ===== 00 导入功能模块 =====
#规定字典的键名和值的类型
from typing import TypedDict

from redis.asyncio import Redis

# Python标准库：异步生成器类型注解
from collections.abc import AsyncGenerator
# Python标准库：异步上下文管理器装饰器，资源的使用，关闭，释放
from contextlib import asynccontextmanager
# FastAPI应用类
from fastapi import FastAPI

# 上一节自己定义的Redis客户端创建函数
from src.core.redis_db import create_auth_redis, create_cache_redis

# ===== 01 定义共享资源字典结构 =====
class State(TypedDict):
    auth_redis:Redis
    cache_redis:Redis

# ===== 02 定义生命周期管理器 =====
@asynccontextmanager
async def lifespan(app:FastAPI) -> AsyncGenerator[State,None]:
    # 程序启动时，创建两个Redis客户端实例
    auth_redis = create_auth_redis()
    cache_redis = create_cache_redis()

    # ===== 运行阶段：共享 Redis 客户端 =====
    #State() 会生成一个普通字典，将两个客户端实例放进去
    #再通过 Python 关键字 yield 交给 FastAPI
    yield State(
        auth_redis = auth_redis,
        cache_redis = cache_redis,
    )
    # ===== 关闭阶段：释放Redis连接资源 =====
    await auth_redis.aclose()
    await cache_redis.aclose()