#第一阶段
from fastapi import FastAPI
from src.dish.router import router
# 第二阶段
from src.lifespan import lifespan
# 自定义函数：注册所有用户相关路由
from src.auth.router import register_fastapi_users_routes
# 已经组装好的用户管理与认证实例
from src.auth.user_manager import fastapi_users

register_fastapi_users_routes(
    app=FastAPI(),
    user_manager=fastapi_users,
)

app = FastAPI(
    title="What2Eat",
    version="0.1.0",
    description="菜品管理系统",
    #告诉 FastAPI：程序启动和关闭时，按照这个函数规定的流程管理资源
    lifespan=lifespan,
)

app = FastAPI(
    title = "What2Eat",
    version = "0.1.0",
    description = "菜品管理系统",
    )


app.include_router(router)