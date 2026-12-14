import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

# 数据库会话依赖
from src.core.deps import get_db

# 用户模型与认证依赖
from src.auth.model import User
from src.auth.user_manager import get_current_user

# HTTP 客户端依赖
from src.weather.dependencies import get_http_client

# 推荐系统请求与响应模型
from src.recommendation.schemas import (
    RecommendRequest,
    RecommendResponse
)

# 推荐业务入口函数
from src.recommendation.service import get_recommendation

#02｜创建路由实例
router = APIRouter(
    prefix="/recommend",
    tags=["Recommendation"]
)
@router.post(
    "",
    response_model=RecommendResponse,
    summary="根据天气智能推荐菜品",
    description="根据当前用户收藏的菜品和城市天气，调用大模型进行智能推荐"
)
async def recommend_dish(
    request_data: RecommendRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
    http_client: httpx.AsyncClient = Depends(get_http_client)
) -> RecommendResponse:
    # 04｜调用推荐业务函数
    try:
        result = await get_recommendation(
            session=session,
            user_id=current_user.id,
            city=request_data.city,
            http_client=http_client,
            model=request_data.model
        )
        return result
    # 业务规则异常，例如用户没有收藏菜品
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    # 大模型网络请求异常
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail="大模型服务调用失败"
        ) from exc

    # 大模型返回的数据不符合业务要求
    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc