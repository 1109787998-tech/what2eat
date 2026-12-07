from fastapi import APIRouter, Depends, Path, Query
from typing import Literal
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.deps import get_db
from src.auth.model import User
from src.auth.user_manager import get_current_user

from src.collections.repository import CollectionRepository
from src.collections.service import CollectionService
from src.collections.schemas import (
    CollectionCreate,
    CollectionUpdate,
    CollectionResponse
)

#创建路由器
#创建一个专门管理收藏夹接口的 APIRouter 实例，由 router 变量接收
router = APIRouter(
    prefix="/collections",
    tags=["Collections"]
)

#创建 Service 依赖函数
async def get_collection_service(
    session: AsyncSession = Depends(get_db)
) -> CollectionService:

    repository = CollectionRepository(session)

    return CollectionService(repository)


#创建收藏夹
@router.post(
    "/",
    response_model=CollectionResponse,
    status_code=201,
    summary="创建收藏夹"
)
# 02｜定义请求处理函数
async def create_collection(
    #通过schemmas的校验
    collection_data:CollectionCreate,
    #注入依赖函数内部已经组装Repository,AsyncSession实例
    service:CollectionService = Depends(get_collection_service),
    #获得当前用户id
    current_user: User = Depends(get_current_user)
)-> CollectionResponse:
 
    new_collection = await service.create_collection(
        collection_data,
        current_user
    )
    return new_collection

#查询单个收藏夹
#01｜注册 GET 路由
@router.get(
    "/{collection_id}",
    response_model=CollectionResponse,
    summary="查询单个收藏夹"
)
async def get_collection(
    collection_id: int = Path(..., description="收藏夹ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> CollectionResponse:

    collection = await service.get_collection_by_id(
        collection_id, current_user
    )

    return collection

#批量查询收藏夹接口
@router.get(
    "/",
    response_model=list[CollectionResponse],
    summary="批量查询收藏夹"
)

async def list_collections(
    search: str | None = Query(None, description="搜索关键词"),
    order_by: Literal["id", "name", "created_at"] = Query(
        "id", description="排序字段"
    ),
    direction: Literal["asc", "desc"] = Query(
        "asc", description="排序方向"
    ),
    limit: int = Query(10, ge=1, le=500),
    offset: int = Query(0, ge=0),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> list[CollectionResponse]:
    
    collections = service.list_collections(
    search=search,
    order_by=order_by,
    direction=direction,
    limit=limit,
    offset=offset,
    current_user=current_user
    )

    return collections

@router.patch(
    "/{collection_id}",
    response_model=CollectionResponse,
    summary="更新收藏夹"
)
async def update_collection(
    collection_data: CollectionUpdate,
    collection_id: int = Path(..., description="收藏夹ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> CollectionResponse:

    collection = await service.update_collection(
        collection_id,
        collection_data,
        current_user
    )

    return collection
#删除收藏夹接口
@router.delete(
    "/{collection_id}",
    status_code=204,
    summary="删除收藏夹"
)
async def delete_collection(
    collection_id: int = Path(..., description="收藏夹ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> None:

    await service.delete_collection(
        collection_id,
        current_user
    )
    
#添加收藏菜品接口
@router.post(
    "/{collection_id}/dishes/{dish_id}",
    response_model=CollectionResponse,
    status_code=200,
    summary="添加菜品到收藏夹"
)
async def add_dish_to_collection(
    collection_id: int = Path(..., description="收藏夹ID"),
    dish_id: int = Path(..., description="菜品ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> CollectionResponse:

    updated_collection = await service.add_dish_to_collection(
        collection_id,
        dish_id,
        current_user
    )

    return updated_collection
#移除收藏菜品接口
@router.delete(
    "/{collection_id}/dishes/{dish_id}",
    response_model=CollectionResponse,
    status_code=200,
    summary="移除收藏夹中的菜品"
)
async def remove_dish_from_collection(
    collection_id: int = Path(..., description="收藏夹ID"),
    dish_id: int = Path(..., description="菜品ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> CollectionResponse:

    updated_collection = await service.remove_dish_from_collection(
        collection_id,
        dish_id,
        current_user
    )

    return updated_collection

#将收藏夹路由注册到主程序
