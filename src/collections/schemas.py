# ===== 01 导入功能模块 =====
# datetime：Python 标准库日期时间类。
from datetime import datetime

# BaseModel：Pydantic 模型基类；Field()：设置字段校验规则和说明。
from pydantic import BaseModel,Field
# Annotated：附加类型元数据；Literal：限制可选值。
from typing import Annotated,Literal

# 第一阶段定义的响应模型类，用于校验收藏夹内每个菜品的数据。
from src.dish.schemas import DishResponse


# ===== 02 公共字段 =====
class CollectionBase(BaseModel):
    """收藏夹公共字段；例如 name=家常菜、note=喜欢吃的菜。"""
    # Field(..., max_length=255)：名称必填，长度最多 255 个字符。
    name: Annotated[
        str,
        Field(..., max_length=255, description="收藏夹名称")
    ]
    
    note: Annotated[
        str | None,
        Field(description="收藏夹备注")
        # 备注允许为 None，字段默认值在下方赋值。
    ] = None

# ===== 03 创建请求模型 =====
class CollectionCreate(CollectionBase):
    """创建请求模型；继承公共字段，FastAPI 校验请求体后创建实例。"""
    pass

# ===== 04 更新请求模型 =====
class CollectionUpdate(CollectionBase):
    """部分更新请求模型；字段允许 None，Service 按提交字段过滤更新数据。"""
    name: Annotated[
    str | None,
    Field(None, max_length=255, description="收藏夹名称")
    ]
    
    note: Annotated[
    str | None,
    Field(None,description="收藏夹备注")
    # 未提交备注时默认 None。
    ] = None


# ===== 05 响应模型 =====
class CollectionResponse(CollectionBase):
    """收藏夹响应模型；规定返回字段及嵌套菜品结构。"""
    id: int
    created_at: datetime
    updated_at: datetime
    # dishes：列表，元素为 DishResponse 实例；校验时逐个读取 Dish ORM 对象的属性。
    dishes:list[DishResponse]

    # model_config：Pydantic 规定的配置属性。
    # from_attributes=True：model_validate() 可读取 ORM 实例的属性并创建响应模型。
    model_config = {"from_attributes": True}

# ===== 06 查询参数模型 =====
class CollectionQueryParams(BaseModel):
    """搜索、排序、分页参数模型；目前 Router 使用独立 Query 参数。"""

    search: Annotated[
        str | None,
        Field(None, description="搜索收藏夹名称")
    ] = None

    order_by : Annotated[
        # 限制客户只能从三个排序字段中选择
        Literal["id", "name", "created_at"],
        # 设置字段说明
        Field(description="排序字段")
      
    ] = "id" # 客户未指定时，默认按照 id 排序

    # asc：升序；desc：降序。
    direction: Annotated[
        Literal["asc", "desc"],
        Field(description="排序方向")
        ]= "asc"

    # 每页最多返回的记录数，范围 1～500。
    limit: Annotated[
        int,
        Field(
            default=10,
            ge=1,
            le=500,
            description="单次最多返回的数据条数，范围为1至500"
        )
    ]

    # 跳过的记录数，例如每页 10 条、第 3 页的 offset 为 20。
    offset: Annotated[  
        int,
        Field(
            default=0,
            ge=0,
            description="查询结果需要跳过的数据条数，必须大于或等于0"
        )  
    ]
