# ===== 01 导入功能模块 =====
# Repository 类提供七种收藏夹数据库操作；Schemas 类提供请求/响应数据结构。
from unittest import result

from src.collections.repository import CollectionRepository
from src.collections.schemas import (
    CollectionCreate,
    CollectionUpdate,
    CollectionResponse
)
# User：认证系统返回的用户 ORM 模型类。
from src.auth.model import User

# IntegrityError：数据库约束异常；HTTPException：FastAPI 接口异常类。
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

# ===== 02 Service 类与初始化 =====
class CollectionService:
    """组织收藏夹业务，调用 Repository、转换模型并处理接口异常。"""

    def __init__(self, repository: CollectionRepository):
        # 接收 Router 依赖函数创建的 CollectionRepository 实例，保存为实例属性。
        self.repository = repository

    # ===== 03 创建收藏夹 =====
    async def create_collection(
    self,
    data: CollectionCreate,
    current_user: User
    ) -> CollectionResponse:
        # model_dump()：Pydantic 实例方法，返回字段字典，如 {'name': '家常菜', 'note': None}。
        dict_data = data.model_dump()  # 将 Pydantic 模型转换为字典
        # 调用仓库 create(data, current_user)，接收保存后的 Collection ORM 实例。
        try:
            item = await self.repository.create(dict_data, current_user)
        except IntegrityError as exc:
            raise HTTPException(
            status_code=409,
            detail="收藏夹名称已存在或数据违反数据库约束"
        ) from exc
        # model_validate()：Pydantic 类方法，读取 ORM 属性、校验并创建 CollectionResponse 实例。
        return CollectionResponse.model_validate(item)

    # ===== 04 查询单个收藏夹 =====
    async def get_collection_by_id(
        self,
        item_id: int,
        current_user: User
    ) -> CollectionResponse:
        # get_by_id(item_id, current_user)：查询属于当前用户的收藏夹，返回 Collection 实例。
        try:
            item = await self.repository.get_by_id(
                item_id, current_user
            )
        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail="收藏夹不存在或不属于当前用户"
            ) from exc
        # 将查询结果转换为 Pydantic 模型并返回
        return CollectionResponse.model_validate(item)

    # ===== 05 批量查询收藏夹 =====
    async def list_collections(
        self,
        *,
        search: str | None = None,
        order_by: str = "id",
        direction: str = "asc",
        limit: int = 10,
        offset: int = 0,
        current_user: User)-> list[CollectionResponse]:
            
        # * 后的形参必须按名称传入；get_all 返回 (列表, 总数)，此处进行元组解包。
        items, total = await self.repository.get_all(
            search=search,
            order_by=order_by,
            direction=direction,
            limit=limit,
            offset=offset,
            current_user=current_user
        )

        # 列表推导式：逐个取出 Collection 实例，创建 CollectionResponse 实例并组成新列表。
        # total 为分页前总数，当前接口暂不返回。
        return [
            CollectionResponse.model_validate(item) 
            for item in items
        ]

    # ===== 06 更新收藏夹 =====
    async def update_collection(
        self,
        item_id: int,
        data: CollectionUpdate,
        current_user: User
    ) -> CollectionResponse:
        # model_dump()：将请求模型转换为仅含待修改字段的字典。
        update_data = data.model_dump(
            # exclude_unset=True：排除客户未提交的字段。
            exclude_unset=True,
            # exclude_none=True：排除 None 值；当前规则不支持主动清空备注。
            exclude_none=True
            )
        try:
            # update(data, item_id, current_user)：返回修改后的 Collection ORM 实例。
            updated = await self.repository.update(
                update_data,item_id, current_user
            )
        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc
        except IntegrityError as exc:
            raise HTTPException(
                status_code=409,
                detail="收藏夹名称已存在或数据违反数据库约束"
            ) from exc
        
        # 按响应模型读取修改后的属性，包括 dishes 中的关联菜品，创建响应实例。
        return CollectionResponse.model_validate(updated)

    # ===== 07 删除收藏夹 =====
    async def delete_collection(
        self, 
        item_id:int,
        current_user: User) -> None:

        try:
            # delete(item_id, current_user)：删除收藏夹及关联记录，成功时返回 None。
            await self.repository.delete(
            item_id, current_user
            )
        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

    # ===== 08 添加收藏菜品 =====
    async def add_dish_to_collection(
        self,
        collection_id: int,
        dish_id: int,
        current_user: User
    ) -> CollectionResponse:
        
        try:
            # 传入收藏夹 ID、菜品 ID 和 User 实例，获取更新后的 Collection 实例。
            result = await self.repository.add_dish_to_collection(
                collection_id,
                dish_id,
                current_user
            )
        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc
        # ValueError：Repository 检测到重复收藏时抛出，转换为 HTTP 409。
        except ValueError as exc:
            raise HTTPException(
                status_code=409,
                detail=str(exc)
            ) from exc
        except IntegrityError as exc:
            raise HTTPException(
                status_code=409,
                detail="收藏关系违反数据库约束"
            ) from exc

        # 将修改后的收藏夹与关联菜品转换为响应模型，返回 Router。
        return CollectionResponse.model_validate(result)

    # 移除收藏夹
    async def remove_dish_from_collection(
        self,
        collection_id: int,
        dish_id: int,
        current_user: User
    ) -> CollectionResponse:

        try:
            # 等待 Repository 完成移除操作，
            # result 接收修改后的 Collection 实例。
            result = await self.repository.remove_dish_from_collection(
                collection_id,
                dish_id,
                current_user
            )

        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

        except IntegrityError as exc:
            raise HTTPException(
                status_code=409,
                detail="收藏关系违反数据库约束"
            ) from exc

        # 读取 Collection 实例属性，校验并创建响应模型实例。
        return CollectionResponse.model_validate(result)