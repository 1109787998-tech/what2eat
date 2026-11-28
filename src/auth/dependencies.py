# ===== 00 导入功能模块 =====
# FastAPI 提供的依赖注入函数
from fastapi import Depends
# 第一阶段自己定义的数据库会话提供函数
from src.core.deps import get_db
# SQLAlchemy 提供的异步数据库会话类
from sqlalchemy.ext.asyncio import AsyncSession

# 第三方库提供的用户数据库操作类
from fastapi_users.db import SQLAlchemyUserDatabase
# 第三方库提供的令牌数据库操作类
from fastapi_users_db_sqlalchemy.access_token import SQLAlchemyAccessTokenDatabase

# 上一节自己定义的两个 ORM 模型类
from src.auth.model import User, AccessToken

# ===== 01 定义用户数据库依赖函数 =====
# 通过 Depends 让 FastAPI 执行 get_db，获取 AsyncSession 数据库会话实例，由 session 接收。
async def get_user_db(session:AsyncSession = Depends(get_db)):
    # 将数据库会话实例和 User ORM 模型类传入 SQLAlchemyUserDatabase，创建具备用户表操作能力的实例。
    # 通过当前函数的 yield 将该实例提供给后续的用户业务管理模块。
    yield SQLAlchemyUserDatabase(session, User)  

# ===== 02 定义令牌数据库依赖函数 =====
# 同样通过 Depends(get_db) 获取数据库会话实例。
async def get_access_token_db(session:AsyncSession = Depends(get_db)):
    # 将数据库会话实例和 AccessToken ORM 模型类传入 SQLAlchemyAccessTokenDatabase。
    # 通过当前函数的 yield 提供访问令牌数据库操作实例，供后续的数据库令牌策略使用。
    yield SQLAlchemyAccessTokenDatabase(session,AccessToken)