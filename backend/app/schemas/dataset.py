"""
数据集数据模式（Dataset Schemas）
==================================

本模块定义了数据集相关的 Pydantic 数据模型，用于数据集的创建、更新
以及 API 响应中的数据集数据序列化。

包含的模型：
- DatasetCreate: 数据集创建时的请求模型
- DatasetUpdate: 数据集信息更新时的请求模型
- DatasetResponse: 数据集信息的响应模型（用于 API 返回）
- DatasetListResponse: 数据集列表的响应模型（包含分页信息）
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class DatasetCreate(BaseModel):
    """
    数据集创建模型

    用于创建新数据集时的请求参数验证。

    Attributes:
        name: 数据集名称，必填
        project_id: 数据集所属项目的 ID，必填
        description: 数据集描述信息，可选
    """

    name: str  # 数据集名称
    project_id: str  # 所属项目 ID
    description: Optional[str] = None  # 数据集描述


class DatasetUpdate(BaseModel):
    """
    数据集更新模型

    用于更新数据集信息时的请求参数验证。
    所有字段均为可选，只需提供需要修改的字段。

    Attributes:
        name: 新的数据集名称，可选
        description: 新的数据集描述信息，可选
    """

    name: Optional[str] = None  # 新数据集名称
    description: Optional[str] = None  # 新数据集描述


class DatasetResponse(BaseModel):
    """
    数据集响应模型

    用于 API 返回数据集信息时的数据序列化。
    配置了 from_attributes=True 以支持从 ORM 模型直接转换。
    包含数据集的基本信息以及文件相关的元数据。

    Attributes:
        id: 数据集唯一标识（UUID 格式）
        name: 数据集名称
        description: 数据集描述信息
        project_id: 数据集所属项目的 ID
        file_path: 数据文件的存储路径
        file_type: 数据文件的类型（如 csv、xlsx、json 等）
        file_size: 数据文件的大小（字节数）
        row_count: 数据集的行数（数据记录条数）
        column_count: 数据集的列数（字段数量）
        column_info: 列的详细信息（如列名、数据类型等，通常为 JSON 结构）
        status: 数据集的状态（如 pending、processing、ready、error 等）
        created_at: 数据集创建时间
    """

    model_config = ConfigDict(from_attributes=True)  # 允许从 ORM 对象创建

    id: str  # 数据集唯一标识
    name: str  # 数据集名称
    description: Optional[str]  # 数据集描述
    project_id: str  # 所属项目 ID
    file_path: Optional[str]  # 文件存储路径
    file_type: Optional[str]  # 文件类型（csv/xlsx/json 等）
    file_size: Optional[int]  # 文件大小（字节）
    row_count: Optional[int]  # 数据行数
    column_count: Optional[int]  # 数据列数
    column_info: Optional[Any]  # 列详细信息（JSON 结构）
    status: str  # 数据集状态（pending/processing/ready/error）
    created_at: datetime  # 创建时间


class DatasetListResponse(BaseModel):
    """
    数据集列表响应模型

    用于 API 返回数据集列表时的数据序列化，包含分页信息。

    Attributes:
        items: 数据集响应对象的列表
        total: 符合条件的数据集总数（用于前端分页计算）
    """

    items: List[DatasetResponse]  # 数据集列表
    total: int  # 数据集总数
