#第一阶段
from fastapi import FastAPI
from src.dish.router import router

# 第二阶段
from src.lifespan import lifespan
# 自定义函数：注册所有用户相关路由
from src.auth.router import register_fastapi_users_routes
# 已经组装好的用户管理与认证实例
from src.auth.user_manager import fastapi_users

# ===== 第三阶段｜导入收藏夹路由 =====
# as：Python 导入别名关键字，用 collection_router 区分菜品 router 实例。
from src.collections.router import router as collection_router

# ===== 第四阶段｜导入天气查询 =====
from src.weather.router import router as weather_router

# ===== 第五阶段｜导入智能推荐路由 =====
from src.recommendation.router import router as recommendation_router
# ===== 02 创建应用实例 =====
app = FastAPI(
    title="What2Eat",
    version="0.1.0",
    description="菜品管理系统",
    #告诉 FastAPI：程序启动和关闭时，按照这个函数规定的流程管理资源
    lifespan=lifespan,
)

# ===== 03 注册用户相关路由 =====
register_fastapi_users_routes(app, fastapi_users)


# ===== 04 注册菜品路由 =====
app.include_router(router)

# ===== 05 注册收藏夹路由 =====
# include_router()：FastAPI 实例方法，接收 APIRouter 实例，将其七个接口注册到应用。
app.include_router(collection_router)

# ===== 06 注册天气查询路由 =====
app.include_router(weather_router)

# ===== 07 注册智能推荐路由 =====
app.include_router(recommendation_router)
