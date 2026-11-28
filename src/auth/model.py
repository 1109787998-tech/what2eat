# ===== 00 导入功能模块 =====
# FastAPI Users 提供的用户基础 ORM 模型类，第三方库已经提前定义好了大部分用户字段，通过继承即可获取这些字段（UUID 主键、邮箱、密码哈希及账号状态等）。
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
# 导入自己定义的数据库模型基类和时间字段类
from src.core.base_model import Base,DateTimeMixin

# SQLAlchemy 提供的字符串字段类型、ORM 类型注解及字段映射函数，用于自行扩展用户名字段。
from sqlalchemy import String
from sqlalchemy.orm import Mapped,mapped_column

# 第三方库提供的访问令牌基础 ORM 模型类，已定义 token、user_id、created_at 等字段。
from fastapi_users_db_sqlalchemy.access_token import SQLAlchemyBaseAccessTokenTableUUID

# ===== 01 定义用户数据库模型 =====
# User：自定义 ORM 模型类。继承用户基础字段、时间字段和数据库映射能力。
class User(SQLAlchemyBaseUserTableUUID,DateTimeMixin,Base):
    # 客户可以设置自己的用户名，数据库字段最大长度为 64，并允许 NULL。
    name:Mapped[str] = mapped_column(
        String(64),
        nullable=True,
    )

# ===== 02 定义访问令牌数据库模型 =====
# 继承令牌基础字段和数据库映射能力。
# 使用数据库令牌策略时，客户登录成功后，系统将访问令牌保存到表中，后续访问接口时可通过令牌识别用户身份。
# 在 alembic/env.py 中导入新模型，然后生成并执行迁移文件。
class AccessToken(SQLAlchemyBaseAccessTokenTableUUID,Base):
    pass 

