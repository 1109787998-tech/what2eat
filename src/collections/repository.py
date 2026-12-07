# Python 标准库：用于标注字典一类的数据
from collections.abc import Mapping
from typing import Any

# SQLAlchemy：数据库约束异常
from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.exc import IntegrityError

# SQLAlchemy：异步数据库会话类
from sqlalchemy.ext.asyncio import AsyncSession

# 第三阶段定义的收藏夹数据库模型类
from src.collections.model import Collection

# 第二阶段定义的用户数据库模型类
from src.auth.model import User

from src.dish.models import Dish

class CollectionRepository:
    """负责收藏夹的数据库操作"""
    # 规定每次最多允许查询500条记录
    MAX_PAGE_SIZE = 500

    def __init__(self, session: AsyncSession):
        # 接收外部传入的数据库会话实例，
        # 保存到自身属性中，供后续所有数据库操作使用。
        self.session = session

    # 创建收藏夹
    async def create(
        self,
        data:Mapping[str, Any],
        current_user: User
        ) -> Collection:

        #data 字典中包含了收藏夹的名称和描述等信息后续由service层传入
        #current_user 是当前登录的用户对象，包含了用户的ID等信息,第二阶段认证系统提供
        item = Collection(**data, user_id=current_user.id)


            # add()：把对象加入当前 Session，等待提交
        self.session.add(item)

        try:
            # commit()：提交数据库事务，真正保存数据
            await self.session.commit()

        except IntegrityError:
            # rollback()：提交失败时回滚事务
            await self.session.rollback()
            raise

        # refresh()：重新读取保存后的记录，包括数据库生成的ID等
        await self.session.refresh(item)

        # 把保存成功的 Item 对象返回给调用者
        return item


    # 根据ID获取收藏夹
    async def get_by_id(
        self,
        item_id: int,
        current_user: User
    ) -> Collection:
        """根据收藏夹ID和当前用户获取收藏夹对象"""

        # 构建查询语句，必须同时满足两个条件：
        # 1. 收藏夹ID等于客户请求的收藏夹ID
        # 2. 收藏夹所属用户ID等于当前登录用户ID
        query = select(Collection).where(
            Collection.id == item_id,
            Collection.user_id == current_user.id
        )

        # 执行查询，返回 ScalarResult 查询结果对象
        result = await self.session.scalars(query)

        # 从查询结果中提取一个 Collection 实例
        # 如果没有符合条件的数据，则返回 None
        item = result.one_or_none()

        # LookupError：Python 内置异常类
        # 没有找到符合条件的收藏夹时，向上层报告查询失败
        if item is None:
            raise LookupError(f"收藏夹 {item_id} 不存在")

        # 返回查询得到的收藏夹实例
        return item


    # 批量查询收藏夹
    async def get_all(
        self,
        *,
        search: str | None = None,
        order_by: str = "id",
        direction: str = "asc",
        limit: int = 10,
        offset: int = 0,
        current_user: User
    ) -> tuple[list[Collection], int]:
        '''批量查询收藏夹。
        # 返回收藏夹列表和总数
        # 返回的列表只包含当前用户拥有的收藏夹
        # 返回的总数也是当前用户拥有的收藏夹总数
        # 返回的列表和总数都是根据查询条件过滤后的结果
        # 返回的列表和总数都是根据排序条件排序后的结果
        '''
    # ==== 01 用户权限 =====
        # 构建查询语句，必须满足两个条件：
        # 1. 收藏夹所属用户ID等于当前登录用户ID
        # 2. 如果客户提供了搜索关键词，则收藏夹名称必须包含该关键词
        query = select(Collection).where(
            Collection.user_id == current_user.id,
        )
    # ===== 02 模糊搜索 =====
        # 判断客户是否输入了搜索关键词
        if search:
    # 将关键词转换成模糊匹配模式
            pattern = f"%{search}%"
    # 在原有查询语句上增加搜索条件
            query = query.where(
                or_(
                Collection.name.ilike(pattern),
                Collection.note.ilike(pattern)
                )
            )

    # ===== 03 排序 =====
        # 限制允许使用的排序字段
        allowed_sort = {"id", "name", "created_at"}

        if order_by not in allowed_sort:
            order_by = "id"

        # 根据客户选择的字段名称获取对应的 ORM 字段
        order_column = getattr(Collection, order_by, Collection.id)

        # 根据客户选择的排序方向添加排序规则
        query = query.order_by(
            desc(order_column) if direction == "desc"
            else asc(order_column)
        )
    # ===== 04 统计查询结果总数 =====
    # 构建数量统计查询语句
        count_query = select(func.count()).select_from(
            # 清除 query 中的排序规则，将其包装成子查询，
            # 以该子查询作为数据来源，构建统计记录总数的查询语句，
            query.order_by(None).subquery()
        )
        # 执行数量统计查询，返回总数
        total = (await self.session.scalar(count_query)) or 0
    # ===== 05 分页 =====
        limit = min(limit, self.MAX_PAGE_SIZE)
        # 限制单次查询数量及偏移范围
        offset = max(offset, 0)

        # 在原有查询语句中添加分页条件，
        # 将生成的新查询语句对象赋值给 paginated_query
        paginated_query = query.offset(offset).limit(limit)

        items = list(await self.session.scalars(paginated_query))
        # 将收藏夹实例列表和符合条件的总记录数
        # 以元组的形式返回给调用者
        return items, total
   
    # ==== 06 更新收藏夹 ====
    async def update(
        self,
        data: Mapping[str, Any],
        item_id: int,
        current_user: User
    ) -> Collection:
        """根据收藏夹ID和当前用户更新收藏夹信息"""
        # 先查询出属于当前用户的收藏夹，不存在时抛出 LookupError
        item = await self.get_by_id(item_id, current_user)

        # 将传入的字段逐个设置到 ORM 对象上
        # 根据 key 中保存的字段名称，将 value 中保存的新值设置到 item 收藏夹实例对应的属性中
        for key, value in data.items():
            setattr(item, key, value)

        try:
            # 提交事务，保存修改
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

        # 重新读取更新后的记录
        await self.session.refresh(item)
        # 将修改后的收藏夹实例返回给 Service 层
        return item

    # ==== 07 删除收藏夹 ====
    async def delete(
        self,
        item_id: int,
        current_user: User
    ) -> None:
        """根据收藏夹ID和当前用户删除收藏夹"""
        # 先查询出属于当前用户的收藏夹，不存在时抛出 LookupError
        item = await self.get_by_id(item_id, current_user)

        # 将对象标记为删除状态
        await self.session.delete(item)

        try:
            # 提交事务，真正删除数据
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

   # ==== 08 添加菜品 ====
   # 添加菜品到收藏夹
    async def add_dish_to_collection(
        self,
        collection_id: int,
        dish_id: int,
        current_user: User
    ) -> Collection:
        
        #02. 获取收藏夹实例
        collection = await self.get_by_id(
        collection_id, current_user
        )  # 确保收藏夹属于当前用户

        #03. 获取菜品实例
        # 构建菜品查询语句
        query = select(Dish).where(Dish.id == dish_id)

        # 执行查询
        result = await self.session.scalars(query)

        # 提取菜品实例
        dish = result.one_or_none()

        # 菜品不存在时抛出异常
        if dish is None:
            raise LookupError(f"菜品 {dish_id} 不存在")

        #  判断是否重复收藏
        if dish in collection.dishes:
            raise ValueError("该菜品已经被收藏")

        # 将查询得到的菜品实例添加到家常菜收藏夹的 dishes 关系属性中
        # 建立两个 ORM 实例之间的收藏关系。
        collection.dishes.append(dish)

        try:
        # 提交事务，真正删除数据
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

        # 重新读取修改后的收藏夹数据
        await self.session.refresh(collection)
        # 将修改后的收藏夹实例返回给 Service 层
        return collection

# === 07移除收藏夹中的菜品 ====
    async def remove_dish_from_collection(
        self,
        collection_id: int,
        dish_id: int,
        current_user: User
    ) -> Collection:
        #02. 获取收藏夹实例
        collection = await self.get_by_id(
        collection_id, current_user
        )  # 确保收藏夹属于当前用户

        #03. 获取菜品实例
        # 构建菜品查询语句
        query = select(Dish).where(Dish.id == dish_id)

        #04. 执行查询
        result = await self.session.scalars(query)

        #05. 提取菜品实例
        dish = result.one_or_none()


        if dish not in collection.dishes:
            raise LookupError("该菜品未被收藏")
        # 从收藏夹中移除菜品
        collection.dishes.remove(dish)  
        # 提交事务，真正删除数据
        try:
        # 提交事务，真正删除数据
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

        # 重新读取修改后的收藏夹数据
        await self.session.refresh(collection)
        # 将修改后的收藏夹实例返回给 Service 层
        return collection
