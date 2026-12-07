from sqlalchemy import Integer,String,Text
from src.core.base_model import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.base_model import DateTimeMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.collections.model import Collection



class Dish(Base,DateTimeMixin):
    __tablename__ = "dishes"
    # ===== 第三阶段｜建立菜品与收藏夹的多对多关系 =====
    # collections：SQLAlchemy 关系集合，包含收藏当前菜品的 Collection 实例。
    # relationship() 通过 secondary 指定中间表；增减关联后提交事务将修改中间表记录。
    collections: Mapped[list["Collection"]] = relationship(
        # 访问收藏了当前菜品的所有 Collection 实例对象
        "Collection",
        # 通过中间表查找关联的收藏夹
        secondary="collection_dish",
        # 对应 Collection 类中的 dishes 属性
        back_populates="dishes",
    )



    id : Mapped[int] = mapped_column(
        Integer,
        primary_key=True, 
        autoincrement=True,
        comment="菜品id",
    )

    name : Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        comment="菜品名称"
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        comment="菜品名称"
    )