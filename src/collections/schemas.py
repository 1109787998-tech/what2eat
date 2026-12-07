from datetime import datetime

from pydantic import BaseModel,Field
from typing import Annotated,Literal

from src.dish.schemas import DishResponse


class CollectionBase(BaseModel):
    ''' 提取多个模型共同使用的字段'''
    name: Annotated[
        str,
        Field(..., max_length=255, description="收藏夹名称")
    ]
    
    note: Annotated[
        str | None,
        Field(description="收藏夹备注")
        #= None：客户没有提交备注时，默认使用 None。
    ] = None

class CollectionCreate(CollectionBase):
    ''' 创建收藏夹时校验名称和备注'''
    pass

class CollectionUpdate(CollectionBase):
    ''' 修改收藏夹时允许只修改部分字段'''
    name: Annotated[
    str | None,
    Field(None, max_length=255, description="收藏夹名称")
    ]
    
    note: Annotated[
    str | None,
    Field(None,description="收藏夹备注")
    #= None：客户没有提交备注时，默认使用 None。
    ] = None


class CollectionResponse(CollectionBase):
    ''' 返回收藏夹信息及其中的菜品'''
    id: int
    created_at: datetime
    updated_at: datetime
    #dishes 中存放多个 DishResponse 实例
    dishes:list[DishResponse]

    # 允许 Pydantic 从 ORM 实例的属性中读取数据
    model_config = {"from_attributes": True}

class CollectionQueryParams(BaseModel):
    ''' 校验搜索、排序和分页参数'''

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

    direction: Annotated[
        Literal["asc", "desc"],
        Field(description="排序方向")
        ]= "asc"

    limit: Annotated[
        int,
        Field(
            default=10,
            ge=1,
            le=500,
            description="单次最多返回的数据条数，范围为1至500"
        )
    ]

    offset: Annotated[  
        int,
        Field(
            default=0,
            ge=0,
            description="查询结果需要跳过的数据条数，必须大于或等于0"
        )  
    ]
