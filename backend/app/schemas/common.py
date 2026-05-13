"""
通用数据模式（Common Schemas）
==============================

本模块定义了项目中通用的 Pydantic 数据模型，
适用于多种 API 接口的统一响应格式。

包含的模型：
- SuccessResponse: 通用成功响应模型（用于各类操作的统一返回格式）
"""

from pydantic import BaseModel
from typing import Optional, Any


class SuccessResponse(BaseModel):
    """
    通用成功响应模型

    用于 API 返回操作结果时的统一数据序列化格式。
    适用于删除、更新、以及其他不需要返回特定数据结构的操作。

    Attributes:
        success: 操作是否成功，默认为 True
        message: 提示消息（如 "删除成功"、"更新完成" 等），可选
        data: 附加数据（某些操作可能需要返回额外信息），可选，类型为任意类型
    """

    success: bool = True  # 操作是否成功
    message: Optional[str] = None  # 提示消息
    data: Optional[Any] = None  # 附加数据
