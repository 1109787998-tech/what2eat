#01｜导入功能模块
from typing import Annotated
from pydantic import BaseModel, Field
#02｜推荐请求模型
class RecommendRequest(BaseModel):
    """推荐请求模型"""

    # 城市名称必填，长度为1～50个字符
    city: Annotated[
        str,
        Field(..., min_length=1, max_length=50,
              description="城市名称，例如成都")
    ]

    # 模型名称可选，未填写时使用系统默认模型
    model: Annotated[
        str | None,
        Field(description="大模型名称")
    ] = None
#03｜单道推荐菜品模型
class DishRecommendation(BaseModel):
    """单道推荐菜品模型"""

    name: Annotated[
        str,
        Field(description="菜品名称")
    ]

    reason: Annotated[
        str,
        Field(description="推荐理由")
    ]
#04｜完整推荐响应模型
class RecommendResponse(BaseModel):
    """推荐响应模型"""

    city: str
    weather: str
    temperature: str

    # 模型嵌套：列表中每一项都是单道推荐菜品
    recommendations: list[DishRecommendation]

    model_used: str