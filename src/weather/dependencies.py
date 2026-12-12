# 告诉类型检查工具某个对象的预期类型
from typing import cast
from fastapi import Request
from httpx import AsyncClient

async def get_http_client(
    request: Request
) -> AsyncClient:
    return cast(
        AsyncClient,
        #state是Request 实例的属性，可以访问生命周期提供的共享资源
        request.state.http_client
    )
