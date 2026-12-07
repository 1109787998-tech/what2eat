from src.collections.repository import CollectionRepository
from src.collections.schemas import (
    CollectionCreate,
    CollectionUpdate,
    CollectionResponse
)
from src.auth.model import User

from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

# 定义类与初始化方法
class CollectionService:
    """收藏夹业务逻辑层"""

    def __init__(self, repository: CollectionRepository):
        self.repository = repository

 # 01｜定义业务方法
    async def create_collection(
    self,
    data: CollectionCreate,
    current_user: User
    ) -> CollectionResponse:
# 02｜转换请求数据
        dict_data = data.model_dump()  # 将 Pydantic 模型转换为字典
# 03｜调用Repository并处理异常
        try:
            item = await self.repository.create(dict_data, current_user)
        except IntegrityError as exc:
            raise HTTPException(
            status_code=409,
            detail="收藏夹名称已存在或数据违反数据库约束"
        ) from exc
# 04｜转换响应数据并返回
        return CollectionResponse.model_validate(item)

#调用 Repository 查询收藏夹
    async def get_collection_by_id(
        self,
        item_id: int,
        current_user: User
    ) -> CollectionResponse:
        # 调用 Repository 查询收藏夹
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

#批量查询收藏夹
    async def get_collection_by_id(
        self,
        *,
        search: str | None = None,
        order_by: str = "id",
        direction: str = "asc",
        limit: int = 10,
        offset: int = 0,
        current_user: User)-> list[CollectionResponse]:
            
        items, total = await self.repository.get_all(
            search=search,
            order_by=order_by,
            direction=direction,
            limit=limit,
            offset=offset,
            current_user=current_user
        )

        return [
            CollectionResponse.model_validate(item) 
            for item in items
        ]

# 更新收藏夹
    async def update_collection(
        self,
        item_id: int,
        data: CollectionUpdate,
        current_user: User
    ) -> CollectionResponse:
    # 将 Pydantic 模型转换为字典
        update_data = data.model_dump(
            #排除客户没有提供的字段
            exclude_unset=True,
            #排除值为 None 的字段
            exclude_none=True
            )
        try:
        # 调用 Repository 更新收藏夹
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
        
        return CollectionResponse.model_validate(updated)

# 删除收藏夹
    async def delete_collection(
        self, 
        item_id:int,
        current_user: User) -> None:

        try:
            await self.repository.delete(
            item_id, current_user
            )
        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

# 添加收藏菜品       
    async def remove_dish_from_collection(
    self,
    collection_id: int,
    dish_id: int,
    current_user: User
    ) -> CollectionResponse:

        try:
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

        return CollectionResponse.model_validate(result)
# 移除收藏菜品
    async def remove_dish_from_collection(
    self,
    collection_id: int,
    dish_id: int,
    current_user: User
    ) -> CollectionResponse:
    
        try:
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

        return CollectionResponse.model_validate(result)
