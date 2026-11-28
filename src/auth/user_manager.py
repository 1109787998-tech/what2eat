# ===== 00 导入功能模块 =====
# UUIDIDMixin：第三方类，通过 parse_id() 方法解析并校验 UUID 类型的用户编号。
# BaseUserManager：第三方泛型类，提供注册、查询、修改、密码处理和登录验证等用户业务方法。
from fastapi_users import BaseUserManager, UUIDIDMixin

# Python 标准库模块，提供 uuid.UUID 用户编号类型。
import uuid
# 自己定义的用户 ORM 模型类。
from auth.model import User

# 自己定义的工程配置类。
from src.core.config import Settings

# Request：FastAPI 提供的 HTTP 请求对象类
from fastapi import Request


# FastAPI 提供的依赖声明函数
from fastapi import Depends
# 第三方库提供的用户数据库操作类
from fastapi_users.db import SQLAlchemyUserDatabase
# 上一节定义的用户数据库操作对象提供函数
from src.auth.dependencies import get_user_db


# ===== 01 实例化 Settings 获取认证密钥 =====
# 创建工程配置实例，读取 .env 中的配置。
settings = Settings()
# 读取 settings 实例的 jwt_secret 属性，由 SECRET 接收密钥字符串。
SECRET = settings.jwt_secret

# ===== 02 定义 UserManager 类 =====
# 客户注册、修改密码、查询用户信息时，需要一个专门处理用户业务的类。
# 第一阶段我们自己编写了 DishService，这次通过继承第三方库提供的 BaseUserManager 获得用户业务处理能力。
# BaseUserManager[User, uuid.UUID] 用于明确管理的用户模型类型和用户 ID 类型。
class UserManager(UUIDIDMixin,BaseUserManager[User, uuid.UUID]):
    # reset_password_token_audience 是密码重置令牌的目标受众属性。
    # 密码重置令牌的签名与验证密钥应配置在 reset_password_token_secret 属性中（当前赋值待修正）。
    reset_password_token_audience = SECRET
    # 设置账号验证令牌的签名与验证密钥
    verification_token_secret = SECRET

    # ===== 03 定义用户业务回调方法 =====
    '''业务需求
    客户注册成功后，企业可能需要执行一些额外操作，例如发送欢迎邮件、记录注册日志。
    FastAPI Users 已经预留了相应的方法，我们可以通过方法重写实现自己的业务需求。'''
    # 注册成功后，父类 create() 方法会调用子类重写的回调方法。
    # self 为当前管理器实例，user 为注册成功的 User 实例，request 为可选的 HTTP 请求对象。
    async def on_after_register(
        self,
        user: User,
        request: Request |None = None,
    ):
        print (f"User {user.id} 已注册")

    # 客户申请重置密码并成功生成令牌后，父类自动调用该方法。
    # token 是父类业务方法提前生成的密码重置令牌；当前仅记录业务日志。
    async def on_after_forgot_password(
        self,
        user: User,
        token: str,
        request: Request | None = None
    ):
        print(f"用户 {user.id} 申请重置密码")

    # 客户申请账号验证并成功生成令牌后，父类自动调用该方法。
    # token 是父类业务方法提前生成的验证令牌；当前仅记录业务日志。
    async def on_after_request_verify(
        self,
        user: User,
        token: str,
        request: Request | None = None
    ):
        print(f"用户 {user.id} 申请账号验证")


# ===== 04 定义用户管理器依赖函数 =====
# 通过 Depends(get_user_db) 让 FastAPI 获取用户数据库操作实例，由 user_db 接收。
async def get_user_manager(
    user_db:SQLAlchemyUserDatabase = Depends(get_user_db)
):
    # 创建用户管理器实例，继承父类的 __init__() 将 user_db 保存到 self.user_db。
    # 通过 yield 提供该实例，后续用户业务方法可以通过它操作用户表。
    yield UserManager(user_db)