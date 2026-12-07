# ===== 01 导入功能模块 =====
# APIRouter：路由管理类；Depends()：声明依赖；Path()/Query()：路径/查询参数校验。
from fastapi import APIRouter, Depends, Path, Query
# Literal：Python 类型标注，限制排序等参数的可选值。
from typing import Literal
from sqlalchemy.ext.asyncio import AsyncSession

# get_db：数据库会话依赖函数，提供 AsyncSession 实例。
from src.core.deps import get_db
from src.auth.model import User
# get_current_user：认证依赖，根据请求令牌获取当前启用的 User 实例。
from src.auth.user_manager import get_current_user

from src.collections.repository import CollectionRepository
from src.collections.service import CollectionService
from src.collections.schemas import (
    CollectionCreate,
    CollectionUpdate,
    CollectionResponse
)

# ===== 02 创建路由实例 =====
# prefix：统一路径前缀；tags：Swagger 分组。router 接收 APIRouter 实例。
router = APIRouter(
    prefix="/collections",
    tags=["Collections"]
)

# ===== 03 创建 Service 依赖函数 =====
async def get_collection_service(
    session: AsyncSession = Depends(get_db)
) -> CollectionService:

    # Depends(get_db) 让 FastAPI 获取会话；session 接收 AsyncSession 实例。
    # 以会话为参数创建 CollectionRepository 实例，内部保存 self.session。
    repository = CollectionRepository(session)

    # 创建 CollectionService 实例，内部保存 self.repository，并返回给路由函数。
    return CollectionService(repository)


# ===== 04 创建收藏夹：POST /collections/ =====
# post()：APIRouter 实例方法，用装饰器注册处理函数；response_model 约束响应；201 表示创建成功。
@router.post(
    "/",
    response_model=CollectionResponse,
    status_code=201,
    summary="创建收藏夹"
)
# 请求处理函数：由 FastAPI 在收到匹配请求时调用。
async def create_collection(
    # FastAPI 读取请求体 JSON，经 CollectionCreate 校验后创建模型实例。
    collection_data:CollectionCreate,
    # Depends()：让框架调用 get_collection_service，获得组装好的 CollectionService 实例。
    service:CollectionService = Depends(get_collection_service),
    # 认证依赖返回 User 实例，后续可使用 current_user.id 确认归属。
    current_user: User = Depends(get_current_user)
)-> CollectionResponse:
 
    # 调用异步业务方法，等待完成，接收 CollectionResponse 实例。
    new_collection = await service.create_collection(
        collection_data,
        current_user
    )
    # 将响应模型交给 FastAPI 序列化为 JSON 并返回客户。
    return new_collection

# ===== 05 查询单个收藏夹：GET /collections/{collection_id} =====
# get()：注册查询接口；路径占位符与函数形参同名。
@router.get(
    "/{collection_id}",
    response_model=CollectionResponse,
    summary="查询单个收藏夹"
)
async def get_collection(
    # Path(...)：FastAPI 路径参数声明，必填且按 int 校验，例如 /collections/1 得到 1。
    collection_id: int = Path(..., description="收藏夹ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> CollectionResponse:

    # 传入收藏夹 ID 与 User 实例，返回该用户所属的 CollectionResponse 实例。
    collection = await service.get_collection_by_id(
        collection_id, current_user
    )

    return collection

# ===== 06 批量查询收藏夹：GET /collections/ =====
# response_model=list[CollectionResponse]：响应为收藏夹列表。
@router.get(
    "/",
    response_model=list[CollectionResponse],
    summary="批量查询收藏夹"
)

async def list_collections(
    # Query()：从 URL 的 ?search=早餐 等查询参数取值并校验。
    search: str | None = Query(None, description="搜索关键词"),
    order_by: Literal["id", "name", "created_at"] = Query(
        "id", description="排序字段"
    ),
    direction: Literal["asc", "desc"] = Query(
        "asc", description="排序方向"
    ),
    # ge/le 为数值上下限；默认每页 10 条，最多 500 条。
    limit: int = Query(10, ge=1, le=500),
    # offset：跳过的条数，默认 0，必须非负。
    offset: int = Query(0, ge=0),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> list[CollectionResponse]:
    
    # list_collections() 是异步业务方法；目标是返回 CollectionResponse 实例列表。
    # 待联调：当前调用缺少 await，实际先得到协程对象，需修正后才能返回查询结果。
    collections = service.list_collections(
    search=search,
    order_by=order_by,
    direction=direction,
    limit=limit,
    offset=offset,
    current_user=current_user
    )

    return collections

# ===== 07 更新收藏夹：PATCH /collections/{collection_id} =====
# patch()：注册部分更新接口；CollectionUpdate 从请求体获取待修改字段。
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

    # 调用更新方法，传入路径 ID、请求模型和 User 实例，接收更新后的响应模型。
    collection = await service.update_collection(
        collection_id,
        collection_data,
        current_user
    )

    return collection
# ===== 08 删除收藏夹：DELETE /collections/{collection_id} =====
# 204：操作成功且响应体为空。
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

    # 等待删除业务完成；Service 返回 None，无需保存结果。
    await service.delete_collection(
        collection_id,
        current_user
    )
    
# ===== 09 添加收藏菜品：POST /collections/{collection_id}/dishes/{dish_id} =====
@router.post(
    "/{collection_id}/dishes/{dish_id}",
    response_model=CollectionResponse,
    status_code=200,
    summary="添加菜品到收藏夹"
)
async def add_dish_to_collection(
    collection_id: int = Path(..., description="收藏夹ID"),
    # 第二个路径参数：例如 /collections/1/dishes/5 得到菜品 ID 5。
    dish_id: int = Path(..., description="菜品ID"),
    service: CollectionService = Depends(get_collection_service),
    current_user: User = Depends(get_current_user)
) -> CollectionResponse:

    # 调用添加收藏业务，接收包含最新菜品列表的 CollectionResponse 实例。
    updated_collection = await service.add_dish_to_collection(
        collection_id,
        dish_id,
        current_user
    )

    return updated_collection
# ===== 10 移除收藏菜品：DELETE /collections/{collection_id}/dishes/{dish_id} =====
# 同一路径由 HTTP 方法区分添加和移除操作。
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

    # 调用移除收藏业务，目标返回解除关联后的 CollectionResponse 实例。
    # 待联调：当前远程 Service 缺少对应方法，需补齐后测试。
    updated_collection = await service.remove_dish_from_collection(
        collection_id,
        dish_id,
        current_user
    )

    return updated_collection

# 路由实例在 src/main.py 通过 app.include_router(collection_router) 注册。
