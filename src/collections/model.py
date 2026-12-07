# ===== 01 导入功能模块 =====
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import UUID,ForeignKey, Integer, String, Text,UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import Base, DateTimeMixin


# 类型检查时导入关联模型，避免运行时循环导入
if TYPE_CHECKING:
    from src.auth.model import User
    from src.dish.models import Dish

# ===== 02 定义收藏夹数据库模型 =====
class Collection(Base, DateTimeMixin):
    """收藏夹数据库模型，关联用户和菜品。"""

    __tablename__ = "collections"
    
    # 设置收藏夹表的联合唯一约束
    # 允许不同用户创建同名收藏夹
    # 限制同一用户重复创建同名收藏夹
    __table_args__ = (
        # 设置联合唯一约束，确保同一用户不能创建重复名称的收藏夹
        UniqueConstraint(
            "user_id",
            "name"
        ),
    )


    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        comment="收藏夹唯一标识符",
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ===== 03 建立用户与收藏夹的关联 =====
    # 定义 user_id 字段，引用user表的主键，建立收藏夹与用户的一对多关系
    user_id: Mapped[uuid.UUID] = mapped_column(
    # 定义数据库字段类型为 UUID
    # as_uuid=True：Python 中使用 uuid.UUID 对象处理该字段
    UUID(as_uuid=True),
    # 将当前字段设置为外键，引用 user 用户表中的 id 主键
    # CASCADE：用户记录被删除时，数据库自动删除该用户所属的收藏夹
    ForeignKey("user.id", ondelete="CASCADE"),
    # 不允许为空，每个收藏夹必须有一个所属用户
    nullable=False
    )

    # ===== 04 建立 ORM 对象访问关系 =====
    # user：我们自己定义的关系属性，用于获取当前收藏夹所属的 User 实例对象
    # Mapped["User"]：声明该属性对应的是一个 User 实例对象
    user: Mapped["User"] = relationship(
    # 指定当前 Collection 类要关联的 ORM 模型类
    "User",
    # 指定 User 类中与当前 user 属性对应的关系属性 collections
    # 建立双向关系，使双方的关联对象能够同步
    back_populates="collections"
    )

    # ===== 05 建立收藏夹与菜品的多对多关系 =====
     # dishes：自定义关系属性，用于获取当前收藏夹中的所有 Dish 实例对象
    dishes: Mapped[list["Dish"]] = relationship(
        # 指定关联的 ORM 模型类
        "Dish",
        # 指定通过 collection_dish 中间表建立收藏夹与菜品的关系
        secondary="collection_dish",
        # 指定 Dish 类中对应的关系属性，建立双向同步关系
        back_populates="collections",
        # 查询收藏夹时，提前通过批量查询加载关联菜品
        lazy="selectin",
    )

# ===== 06 定义收藏夹与菜品的中间表 =====
class CollectionDish(Base):
    """收藏夹与菜品的多对多关系中间表。"""
    __tablename__ = "collection_dish"

    # 为数据库表添加中文说明
    __table_args__ = ({"comment": "收藏-菜品 中间表"},)

    # 收藏夹 ID：引用收藏夹表的主键
    # 收藏夹被删除时，自动删除对应的收藏关系
    collection_id:Mapped[int] = mapped_column(
        ForeignKey("collections.id", ondelete="CASCADE"),
        primary_key=True
    )

    # 菜品 ID：引用菜品表的主键
    # 菜品被删除时，自动删除对应的收藏关系
    dish_id: Mapped[int] = mapped_column(
        ForeignKey("dishes.id", ondelete="CASCADE"),
        primary_key=True
    )


        