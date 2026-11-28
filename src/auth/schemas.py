# ===== 00 导入功能模块 =====
# Python 标准库模块，用于处理 UUID 类型的用户编号
import uuid
# Python 标准库提供的日期时间类型
from datetime import datetime
# FastAPI Users 提供的用户数据校验模块
from fastapi_users import schemas
# Pydantic 提供的字段配置函数
from pydantic import Field

# ===== 01 定义用户信息响应模型 =====
# 继承第三方库提供的用户基础校验模型，uuid.UUID 指定用户 ID 类型。
# 客户登录后，想查看自己的账号信息，系统需要从数据库中获取用户数据，并按照规定的格式返回给客户
class UserRead(schemas.BaseUser[uuid.UUID]):
    """用户信息响应模型，用于返回用户公开信息。"""
    # 用户昵称：响应中必须包含该字段，值允许为 None，字符串最大长度为 64。
    name: str| None  = Field(max_length=64, description="用户昵称")
    # 用户注册时间
    created_at: datetime = Field(..., description="用户注册时间")
    # 用户更新时间
    updated_at: datetime = Field(..., description="用户更新时间")

# ===== 02 定义用户注册数据校验模型 =====
# BaseUserCreate：第三方库提供的用户注册基础校验类，我们只需要继承它，再扩展用户名字段
# 客户注册账号时，需要提交邮箱、密码，也可以填写用户名
class UserCreate(schemas.BaseUserCreate):
    """用户注册数据校验模型，用于校验用户注册时提交的数据。"""
    # 用户名允许为空，默认值为None，最大长度64
    name: str | None = Field(None, max_length=64, description="用户昵称")

# ===== 03 定义用户信息更新模型 =====
# 客户已经注册了账号，现在想修改自己的用户名、邮箱或者密码
# 定义一个数据校验模型，允许客户选择需要修改的字段
# 继承第三方库提供的用户修改基础校验类
class UserUpdate(schemas.BaseUserUpdate):
    """用户信息更新数据校验模型，用于校验用户修改资料时提交的数据。"""
    # 扩展用户名字段：可省略，允许传入 None，最大长度为 64。
    # 部分更新时，可通过 model_dump(exclude_unset=True) 只提取客户实际提交的字段。
    name: str | None = Field(None, max_length=64, description="用户昵称")
    
