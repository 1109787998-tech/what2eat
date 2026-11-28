# UUIDIDMixin提供 UUID 解析能力
# BaseUserManager 提供用户业务处理方法
from fastapi_users import BaseUserManager, UUIDIDMixin

import uuid
from auth.model import User

from src.core.config import Settings

# Request：FastAPI提供的HTTP请求对象类
from fastapi import Request


# FastAPI提供的依赖声明函数
from fastapi import Depends
# 第三方库提供的用户数据库操作类
from fastapi_users.db import SQLAlchemyUserDatabase
# 定义的用户数据库操作对象提供函数
from src.auth.dependencies import get_user_db


# 01 实例化Settings获取认证密钥
# 创建工程配置实例，读取.env中的配置
settings = Settings()
# 获取用户认证安全密钥
SECRET = settings.jwt_secret

# 02 定义 UserManager 类
#客户注册、修改密码、查询用户信息时，需要一个专门处理用户业务的类
#第一阶段我们自己编写了 DishService，这次通过继承第三方库提供的 BaseUserManager 获得用户业务处理能力，让用户业务管理实例同时具备操作用户表的能力
#BaseUserManager[User, uuid.UUID]于明确管理的用户模型类型和用户 ID 类型
class UserManager(UUIDIDMixin,BaseUserManager[User, uuid.UUID]):
    # 设置密码重置令牌的签名与验证密钥  
    reset_password_token_audience = SECRET
    # 设置账号验证令牌的签名与验证密钥
    verification_token_secret = SECRET

    # 03 用户注册成功后的回调方法
    '''业务需求
    客户注册成功后，企业可能需要执行一些额外操作，例如发送欢迎邮件、记录注册日志。
    FastAPI Users 已经预留了相应的方法，我们可以通过方法重写实现自己的业务需求。'''
    async def on_after_register(
        self,
        user: User,
        request: Request |None = None,
    ):
        print (f"User {user.id} 已注册")

    # 客户申请重置密码后，自动调用该方法
    async def on_after_forgot_password(
        self,
        user: User,
        token: str,
        request: Request | None = None
    ):
        print(f"用户 {user.id} 申请重置密码")

    # 客户申请账号验证后，自动调用该方法
    async def on_after_request_verify(
        self,
        user: User,
        token: str,
        request: Request | None = None
    ):
        print(f"用户 {user.id} 申请账号验证")


#04 定义用户管理器依赖函数
# 通过Depends获取用户数据库操作实例
async def get_user_manager(
    user_db:SQLAlchemyUserDatabase = Depends(get_user_db)
):
     # 创建用户管理器实例，并提供给调用方
    yield UserManager(user_db)