# ===== 00 导入功能模块 =====
# FastAPI Users 提供的用户基础 ORM 模型类，第三方库已经提前定义好了大部分用户字段，通过继承即可获取这些字段（UUID 主键、邮箱、密码哈希及账号状态等）。
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
# 导入自己定义的数据库模型基类和时间字段类
from src.core.base_model import Base,DateTimeMixin
# 第三阶段
from typing import TYPE_CHECKING

# SQLAlchemy 提供的字符串字段类型、ORM 类型注解及字段映射函数，用于自行扩展用户名字段。
from sqlalchemy import String
from sqlalchemy.orm import Mapped,mapped_column, relationship

# 第三方库提供的访问令牌基础 ORM 模型类，已定义 token、user_id、created_at 等字段。
from fastapi_users_db_sqlalchemy.access_token import SQLAlchemyBaseAccessTokenTableUUID

# 类型检查时导入 Collection 类，避免运行时循环导入
if TYPE_CHECKING:
    from src.collections.model import Collection

##02 定义 User 类
class User(SQLAlchemyBaseUserTableUUID,DateTimeMixin,Base):
    # 客户可以设置自己的用户名，数据库字段最大长度为 64，并允许 NULL。
    name:Mapped[str] = mapped_column(
        String(64),
        nullable=True,
    )

    # ===== 第三阶段｜建立用户与收藏夹的一对多关系 =====
    # collections：relationship() 定义的关联集合，包含该用户的 Collection 实例。
    # back_populates='user' 与 Collection.user 配对，实现双向对象访问。
    collections: Mapped[list["Collection"]] = relationship(
        back_populates="user",
        # 设置 ORM 级联操作规则，包含关联对象的删除
        cascade="all, delete",
        # 未加载收藏夹时，由数据库执行级联删除
        passive_deletes=True,
    )

# ===== 02 定义访问令牌数据库模型 =====
# 继承令牌基础字段和数据库映射能力。
# 使用数据库令牌策略时，客户登录成功后，系统将访问令牌保存到表中，后续访问接口时可通过令牌识别用户身份。
# 在 alembic/env.py 中导入新模型，然后生成并执行迁移文件。
class AccessToken(SQLAlchemyBaseAccessTokenTableUUID,Base):
    pass 

