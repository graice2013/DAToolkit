"""
用户数据模式（User Schemas）
============================

本模块定义了用户相关的 Pydantic 数据模型，用于用户注册、信息更新
以及 API 响应中的用户数据序列化。

包含的模型：
- UserCreate: 用户注册/创建时的请求模型
- UserUpdate: 用户信息更新时的请求模型
- UserResponse: 用户信息的响应模型（用于 API 返回）
"""

from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """
    用户创建模型

    用于用户注册或创建新用户时的请求参数验证。
    包含创建用户所必需的基本信息字段。

    Attributes:
        username: 用户名，用户登录的唯一标识，必填
        email: 用户邮箱地址，使用 EmailStr 进行格式验证，必填
        password: 用户密码，必填（具体强度验证在业务层处理）
        full_name: 用户全名/显示名称，可选字段
    """

    username: str  # 用户名，登录标识
    email: EmailStr  # 邮箱地址，自动验证格式
    password: str  # 密码
    full_name: Optional[str] = None  # 全名，可选


class UserUpdate(BaseModel):
    """
    用户更新模型

    用于更新用户信息时的请求参数验证。
    所有字段均为可选，用户只需提供需要修改的字段即可。

    Attributes:
        email: 新的邮箱地址，可选，提供时会验证格式
        full_name: 新的全名/显示名称，可选
    """

    email: Optional[EmailStr] = None  # 新邮箱地址，可选
    full_name: Optional[str] = None  # 新全名，可选


class UserResponse(BaseModel):
    """
    用户响应模型

    用于 API 返回用户信息时的数据序列化。
    配置了 from_attributes=True 以支持从 ORM 模型（数据库对象）直接转换。

    Attributes:
        id: 用户唯一标识（UUID 格式）
        username: 用户名
        email: 用户邮箱地址
        full_name: 用户全名/显示名称
        role: 用户角色（如 admin、user 等）
        is_active: 用户是否处于激活状态
        created_at: 用户创建时间
        updated_at: 用户信息最后更新时间
    """

    model_config = ConfigDict(from_attributes=True)  # 允许从 ORM 对象创建

    id: str  # 用户唯一标识
    username: str  # 用户名
    email: EmailStr  # 邮箱地址
    full_name: Optional[str]  # 全名
    role: str  # 用户角色
    is_active: bool  # 是否激活
    created_at: datetime  # 创建时间
    updated_at: Optional[datetime] = None  # 最后更新时间
