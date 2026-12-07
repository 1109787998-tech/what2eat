# ===== 00 导入功能模块 =====
# UUIDIDMixin：第三方类，通过 parse_id() 方法解析并校验 UUID 类型的用户编号。
# BaseUserManager：第三方泛型类，提供注册、查询、修改、密码处理和登录验证等用户业务方法。
from fastapi_users import BaseUserManager, UUIDIDMixin

# Python 标准库模块，提供 uuid.UUID 用户编号类型。
import uuid
# 自己定义的用户 ORM 模型类。
from src.auth.model import User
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

# 第三方库提供的 Cookie 令牌传输类
from fastapi_users.authentication import CookieTransport
# 第三方库提供的 Bearer 令牌传输类
from fastapi_users.authentication import BearerTransport

# 第三方库：Redis令牌管理策略类
# 提供登录令牌的生成、保存、查询和删除能力
from fastapi_users.authentication import RedisStrategy
# 第三方库：异步Redis客户端类
from redis.asyncio import Redis
# 自定义函数：获取已经创建的Redis客户端实例
from src.core.redis_db import get_auth_redis

# 后端认证实例，将令牌传输方式和令牌管理策略组合起来
from fastapi_users.authentication import AuthenticationBackend 

#
from fastapi_users import FastAPIUsers

# AccessTokenDatabase：第三方库提供的令牌数据库操作接口
# DatabaseStrategy：第三方库提供的数据库令牌策略类
from fastapi_users.authentication.strategy.db  import(
        AccessTokenDatabase,
        DatabaseStrategy
)
# 自己定义的访问令牌 ORM 模型类
from src.auth.model import AccessToken
# 自己定义的令牌数据库操作实例提供函数
from src.auth.dependencies import get_access_token_db



# ===== 01 实例化 Settings 获取认证密钥 =====
# 创建工程配置实例，读取 .env 中的配置。
settings = Settings()
# 读取 settings 实例的 jwt_secret 属性，由 SECRET 接收密钥字符串。
SECRET = settings.jwt_secret

# 02 定义 UserManager 类
#客户注册、修改密码、查询用户信息时，需要一个专门处理用户业务的类
#第一阶段我们自己编写了 DishService，这次通过继承第三方库提供的 BaseUserManager 获得用户业务处理能力
#BaseUserManager[User, uuid.UUID]于明确管理的用户模型类型和用户 ID 类型
class UserManager(UUIDIDMixin,BaseUserManager[User, uuid.UUID]):
    # reset_password_token_audience 是密码重置令牌的目标受众属性。
    # 密码重置令牌的签名与验证密钥应配置在 reset_password_token_secret 属性中（当前赋值待修正）。
    reset_password_token_secret = SECRET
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

# ===== 05 配置令牌传输方式 =====
# 创建 Cookie 传输实例，设置 Cookie 有效期为3600秒
cookie_transport = CookieTransport(cookie_max_age=3600)
# 创建 Bearer 令牌传输实例，指定获取令牌的登录接口路径
# tokenUrl	初始化方法的必填参数	指定获取令牌的登录接口地址
bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")

# ===== 06 配置数据库令牌策略 =====
def get_database_strategy(
    access_token_db: AccessTokenDatabase[AccessToken]= Depends(get_access_token_db),
)-> DatabaseStrategy:
    # 传入令牌数据库操作实例，设置令牌有效期为3600秒
    return DatabaseStrategy(
        access_token_db,
        lifetime_seconds=3600
    )

# ===== 07 Redis令牌管理策略 =====
def get_redis_strategy(
        auth_redis:Redis = Depends(get_auth_redis)
) -> RedisStrategy:

    return RedisStrategy(
        auth_redis,
        lifetime_seconds=3600
    )

# ===== 08 PostgreSQL认证方案实例 =====
# 创建认证后端实例，将令牌传输方式和令牌管理策略组合起来
# name 是认证后端名称，用于区分不同的认证方式
# transport 是令牌传输方式，get_strategy 是令牌管理策略获取函数
# 这里使用 Cookie + DatabaseStrategy
database_auth_backend = AuthenticationBackend(
    name="database_auth_strategy",
    transport=cookie_transport,
    get_strategy=get_database_strategy
)

# ===== 09 创建 Redis 认证方案 =====
# 创建认证后端实例
# Bearer + RedisStrategy
redis_auth_backend = AuthenticationBackend(
    name="redis_auth_Strategy",
    transport=bearer_transport,
    get_strategy=get_redis_strategy
)

# ===== 09 组合用户管理器与认证方案 =====
# 提供生成用户接口、获取当前登录用户等能力
# User 自定义 ORM 模型类，指定管理哪种用户对象
# uuid.UUID  指定用户 ID 的数据类型
fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [redis_auth_backend,database_auth_backend]
)
# ===== 第三阶段｜获取当前登录用户 =====
# current_user()：FastAPIUsers 实例方法，返回可供 Depends() 使用的认证依赖函数。
# active=True 要求用户已登录且账号启用；请求执行时认证依赖返回 User ORM 实例。
# 收藏夹 Router 使用 current_user.id 校验收藏夹归属。
get_current_user = fastapi_users.current_user(
    active = True
)
# 已登录、账号启用且账号已验证时，认证依赖才返回 User 实例。
current_verified_user = fastapi_users.current_user(
    active = True, verified = True
)
# 已登录、账号启用且具有超级用户权限时，认证依赖才返回 User 实例。
current_superuser = fastapi_users.current_user(
    active = True,superuser = True
)