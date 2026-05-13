"""
项目数据模式（Project Schemas）
================================

本模块定义了项目相关的 Pydantic 数据模型，用于项目的创建、更新
以及 API 响应中的项目数据序列化。

包含的模型：
- ProjectCreate: 项目创建时的请求模型
- ProjectUpdate: 项目信息更新时的请求模型
- ProjectResponse: 项目信息的响应模型（用于 API 返回）
- ProjectListResponse: 项目列表的响应模型（包含分页信息）
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List


class ProjectCreate(BaseModel):
    """
    项目创建模型

    用于创建新项目时的请求参数验证。

    Attributes:
        name: 项目名称，必填
        description: 项目描述信息，可选
    """

    name: str  # 项目名称
    description: Optional[str] = None  # 项目描述


class ProjectUpdate(BaseModel):
    """
    项目更新模型

    用于更新项目信息时的请求参数验证。
    所有字段均为可选，只需提供需要修改的字段。

    Attributes:
        name: 新的项目名称，可选
        description: 新的项目描述信息，可选
    """

    name: Optional[str] = None  # 新项目名称
    description: Optional[str] = None  # 新项目描述


class ProjectResponse(BaseModel):
    """
    项目响应模型

    用于 API 返回单个项目信息时的数据序列化。
    配置了 from_attributes=True 以支持从 ORM 模型直接转换。

    Attributes:
        id: 项目唯一标识（UUID 格式）
        name: 项目名称
        description: 项目描述信息
        user_id: 项目所属用户的 ID
        created_at: 项目创建时间
        updated_at: 项目信息最后更新时间
    """

    model_config = ConfigDict(from_attributes=True)  # 允许从 ORM 对象创建

    id: str  # 项目唯一标识
    name: str  # 项目名称
    description: Optional[str]  # 项目描述
    user_id: str  # 所属用户 ID
    created_at: datetime  # 创建时间
    updated_at: Optional[datetime] = None  # 最后更新时间


class ProjectListResponse(BaseModel):
    """
    项目列表响应模型

    用于 API 返回项目列表时的数据序列化，包含分页信息。

    Attributes:
        items: 项目响应对象的列表
        total: 符合条件的项目总数（用于前端分页计算）
    """

    items: List[ProjectResponse]  # 项目列表
    total: int  # 项目总数
