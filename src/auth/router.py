# ===== 00 导入功能模块 =====
# 用户管理与认证功能类
from fastapi_users import FastAPIUsers
# FastAPI应用类
from fastapi import FastAPI
# 自定义文档增强函数：为 OpenAPI 接口及响应头添加中文说明
from src.core.openapi_docs import register_openapi_docs

# 自定义的两个认证后端实例,这两个后端都完成了组装
from src.auth.user_manager import (
    database_auth_backend,
    redis_auth_backend,
)
# schemas的基础表
from src.auth.schemas import (
    UserCreate,
    UserRead,
    UserUpdate
)

# ===== 01 定义用户路由注册函数 =====
def register_fastapi_users_routes(
    app: FastAPI,
    fastapi_users:FastAPIUsers,
)->None:
    # 注册Redis登录、退出登录接口
    app.include_router(
        fastapi_users.get_auth_router(redis_auth_backend),
        prefix="/auth/jwt",
        tags=["auth"],
    )
    # 注册数据库登录、退出登录接口
    app.include_router(
        fastapi_users.get_auth_router(database_auth_backend),
        prefix="/auth/cookie",
        tags=["auth"],
    )    
    # 注册用户注册接口
    app.include_router(
        fastapi_users.get_register_router(UserRead,UserCreate,),
        prefix="/auth",
        tags=["auth"],
    )
    #准备好客户忘记密码、重新设置密码所需的两个接口
    app.include_router(
        fastapi_users.get_reset_password_router(),
        prefix="/auth",
        tags=["auth"],
        )
    # 用户账号验证路由，准备好申请账号验证和提交验证令牌的两个接口
    # 客户注册账号后，系统需要确认客户是否拥有该邮箱
    # 并在验证成功后，将数据库中的 is_verified 字段更新为 True。
    app.include_router(
        fastapi_users.get_verify_router(UserRead),
        prefix="/auth",
        tags=["auth"],
    )
    #客户已经注册并登录了 What2Eat，主要负责校验用户或管理员提交的修改数据，
    #删除用户时只需要指定用户 ID，并检查管理员权限
    #三方库帮我们提前准备好查询、修改、删除用户信息的接口及相应的业务处理函数
    app.include_router(
        fastapi_users.get_users_router(UserRead,UserUpdate),
        prefix="/users",
        tags=["users"],
    )

    # 注册中文接口文档增强功能；打开 /docs 时才生成文档，
    # 因此随后由 main.py 注册的菜品路由也会包含在文档中。
    register_openapi_docs(app)
