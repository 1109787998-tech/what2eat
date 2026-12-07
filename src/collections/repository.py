# ===== 01 导入功能模块 =====
# Mapping：Python 标准库映射类型；Any：允许任意类型的值。
from collections.abc import Mapping
from typing import Any

# SQLAlchemy：select() 构建查询；asc()/desc() 排序；or_() 组合或条件；func.count() 统计数量。
from sqlalchemy import asc, desc, func, or_, select
# IntegrityError：SQLAlchemy 数据库完整性约束异常。
from sqlalchemy.exc import IntegrityError

# SQLAlchemy：异步数据库会话类
from sqlalchemy.ext.asyncio import AsyncSession

# 第三阶段定义的收藏夹数据库模型类
from src.collections.model import Collection

# 第二阶段定义的用户数据库模型类
from src.auth.model import User

# 第一阶段定义的菜品 ORM 模型类。
from src.dish.models import Dish

# ===== 02 Repository 类与初始化 =====
class CollectionRepository:
    """封装收藏夹数据库操作。session 由 Router 依赖函数提供，供各实例方法查询及提交事务。"""
    # 规定每次最多允许查询500条记录
    MAX_PAGE_SIZE = 500

    def __init__(self, session: AsyncSession):
        # 接收外部传入的数据库会话实例，
        # 保存到自身属性中，供后续所有数据库操作使用。
        self.session = session

    # ===== 03 创建收藏夹 =====
    async def create(
        self,
        data:Mapping[str, Any],
        current_user: User
        ) -> Collection:

        """接收字段字典与当前 User 实例，创建并返回 Collection 实例。"""
        # **data：将字典拆成关键字参数，例如 name='家常菜'、note='备注'。
        # current_user.id 来自认证系统；将其写入 user_id，明确收藏夹归属。
        item = Collection(**data, user_id=current_user.id)


        # add()：AsyncSession 实例方法，接收 ORM 实例，将其加入当前会话等待写入。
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

        # 将保存成功的 Collection 实例返回给 Service。
        return item


    # ===== 04 根据 ID 获取收藏夹 =====
    async def get_by_id(
        self,
        item_id: int,
        current_user: User
    ) -> Collection:
        """根据收藏夹ID和当前用户获取收藏夹对象"""

        # select() 返回 Select 查询对象；where() 添加条件，尚未执行数据库查询。
        # 必须同时满足两个条件：
        # 1. 收藏夹ID等于客户请求的收藏夹ID
        # 2. 收藏夹所属用户ID等于当前登录用户ID
        query = select(Collection).where(
            Collection.id == item_id,
            Collection.user_id == current_user.id
        )

        # scalars(query)：AsyncSession 异步方法，执行查询并返回 ScalarResult 结果对象。
        result = await self.session.scalars(query)

        # one_or_none()：ScalarResult 实例方法，提取唯一 Collection 实例。
        # 如果没有符合条件的数据，则返回 None
        item = result.one_or_none()

        # LookupError：Python 内置异常类
        # 没有找到符合条件的收藏夹时，向上层报告查询失败
        if item is None:
            raise LookupError(f"收藏夹 {item_id} 不存在")

        # 返回查询得到的收藏夹实例
        return item


    # ===== 05 批量查询收藏夹 =====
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
        """按用户、搜索条件、排序和分页查询收藏夹。

        返回 (items, total) 元组：items 为当前页 Collection 实例列表；
        total 为搜索后、分页前符合条件的记录总数。
        """
        # 01｜用户权限
        # 基础查询只匹配当前用户；后续有搜索词时再增加名称或备注的匹配条件。
        query = select(Collection).where(
            Collection.user_id == current_user.id,
        )
        # 02｜模糊搜索
        # 判断客户是否输入了搜索关键词
        if search:
            # % 是匹配任意字符的通配符，例如 %早餐% 匹配包含“早餐”的内容。
            pattern = f"%{search}%"
            # or_()：名称或备注任一匹配即可；ilike() 执行不区分大小写的模糊匹配。
            query = query.where(
                or_(
                Collection.name.ilike(pattern),
                Collection.note.ilike(pattern)
                )
            )

        # 03｜排序
        # 限制允许使用的排序字段
        allowed_sort = {"id", "name", "created_at"}

        if order_by not in allowed_sort:
            order_by = "id"

        # getattr(对象, 属性名, 默认值)：Python 内置函数，按字符串取得 ORM 字段。
        order_column = getattr(Collection, order_by, Collection.id)

        # order_by()：Select 实例方法；desc()/asc() 生成降序或升序表达式。
        query = query.order_by(
            desc(order_column) if direction == "desc"
            else asc(order_column)
        )
        # 04｜统计查询结果总数（分页前）
        # func.count() 构建计数表达式；select_from() 指定统计的数据来源。
        count_query = select(func.count()).select_from(
            # 清除 query 中的排序规则，将其包装成子查询，
            # 以该子查询作为数据来源，构建统计记录总数的查询语句，
            query.order_by(None).subquery()
        )
        # scalar()：AsyncSession 异步方法，返回第一行第一列的值；无值时使用 0。
        total = (await self.session.scalar(count_query)) or 0
        # 05｜分页
        # min()、max()：Python 内置函数，限制查询上限及非负偏移量。
        limit = min(limit, self.MAX_PAGE_SIZE)
        # 限制单次查询数量及偏移范围
        offset = max(offset, 0)

        # offset() 跳过指定条数；limit() 限制返回数量。两者返回新的 Select 对象。
        paginated_query = query.offset(offset).limit(limit)

        # 执行分页查询，用 list() 将 ScalarResult 中的 Collection 实例收集为列表。
        items = list(await self.session.scalars(paginated_query))
        # 将收藏夹实例列表和符合条件的总记录数
        # 以元组的形式返回给调用者
        return items, total
   
    # ===== 06 更新收藏夹 =====
    async def update(
        self,
        data: Mapping[str, Any],
        item_id: int,
        current_user: User
    ) -> Collection:
        """根据收藏夹ID和当前用户更新收藏夹信息"""
        # 先查询出属于当前用户的收藏夹，不存在时抛出 LookupError
        item = await self.get_by_id(item_id, current_user)

        # items()：字典/映射对象方法，遍历键值对；setattr()：Python 内置函数。
        # 例如 data={'note': '晚餐'} 时，循环一次，将 item.note 设置为 '晚餐'。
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

    # ===== 07 删除收藏夹 =====
    async def delete(
        self,
        item_id: int,
        current_user: User
    ) -> None:
        """根据收藏夹ID和当前用户删除收藏夹"""
        # 先查询出属于当前用户的收藏夹，不存在时抛出 LookupError
        item = await self.get_by_id(item_id, current_user)

        # delete(item)：AsyncSession 异步方法，将 ORM 实例标记为待删除。
        await self.session.delete(item)

        try:
            # 提交事务，删除收藏夹及其关联记录，保留菜品本身。
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

    # ===== 08 添加菜品到收藏夹 =====
    async def add_dish_to_collection(
        self,
        collection_id: int,
        dish_id: int,
        current_user: User
    ) -> Collection:
        
        # 01｜获取属于当前用户的 Collection 实例
        collection = await self.get_by_id(
        collection_id, current_user
        )  # 确保收藏夹属于当前用户

        # 02｜获取 Dish 实例
        # 构建菜品查询语句
        query = select(Dish).where(Dish.id == dish_id)

        # 执行查询
        result = await self.session.scalars(query)

        # 提取菜品实例
        dish = result.one_or_none()

        # 菜品不存在时抛出异常
        if dish is None:
            raise LookupError(f"菜品 {dish_id} 不存在")

        # in：Python 成员判断运算符，检查 Dish 实例是否已存在于关联列表。
        if dish in collection.dishes:
            raise ValueError("该菜品已经被收藏")

        # dishes：SQLAlchemy InstrumentedList 关联集合；append(dish) 添加 Dish 实例，返回 None。
        # 例如将红烧肉加入家常菜，提交后 collection_dish 新增对应的 ID 组合记录。
        collection.dishes.append(dish)

        try:
            # 提交事务，将新增收藏关系写入中间表。
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

        # 重新读取修改后的收藏夹数据
        await self.session.refresh(collection)
        # 将修改后的收藏夹实例返回给 Service 层
        return collection

    # ===== 09 移除收藏夹中的菜品 =====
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

        # 执行查询，返回 ScalarResult 实例。
        result = await self.session.scalars(query)

        # one_or_none() 提取 Dish 实例；未匹配时为 None。
        dish = result.one_or_none()


        # not in：检查菜品是否未被收藏；当前实现也将菜品不存在归为此错误。
        if dish not in collection.dishes:
            raise LookupError("该菜品未被收藏")
        # remove(dish)：关联列表实例方法，移除指定 Dish 实例，返回 None。
        # 例如取消红烧肉收藏，仅解除当前收藏夹与菜品的关联。
        collection.dishes.remove(dish)  
        try:
            # 提交事务，删除中间表对应的关联记录，保留收藏夹及菜品。
            await self.session.commit()
        except IntegrityError:
            # 提交失败时回滚事务
            await self.session.rollback()
            raise

        # 重新读取修改后的收藏夹数据
        await self.session.refresh(collection)
        # 将修改后的收藏夹实例返回给 Service 层
        return collection
