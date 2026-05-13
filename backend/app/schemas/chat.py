"""
AI 对话数据模式（Chat Schemas）
================================

本模块定义了 AI 对话相关的 Pydantic 数据模型，用于对话消息的发送、
会话的创建与管理以及 API 响应中的对话数据序列化。

包含的模型：
- ChatMessageCreate: 聊天消息发送时的请求模型
- ChatMessageResponse: 聊天消息的响应模型（用于 API 返回）
- ConversationCreate: 会话创建时的请求模型
- ConversationResponse: 会话信息的响应模型（用于 API 返回）
- ConversationListResponse: 会话列表的响应模型（包含分页信息）
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class ChatMessageCreate(BaseModel):
    """
    聊天消息创建模型

    用于用户发送聊天消息时的请求参数验证。

    Attributes:
        content: 消息内容（用户输入的问题或指令），必填
        conversation_id: 所属会话的 ID，可选（不提供时将自动创建新会话）
        project_id: 关联项目的 ID，可选（用于将对话绑定到特定项目上下文）
    """

    content: str  # 消息内容
    conversation_id: Optional[str] = None  # 所属会话 ID，不提供则创建新会话
    project_id: Optional[str] = None  # 关联项目 ID


class ChatMessageResponse(BaseModel):
    """
    聊天消息响应模型

    用于 API 返回聊天消息信息时的数据序列化。
    配置了 from_attributes=True 以支持从 ORM 模型直接转换。

    Attributes:
        id: 消息唯一标识（UUID 格式）
        content: 消息内容
        role: 消息角色（如 user 表示用户消息，assistant 表示 AI 回复）
        conversation_id: 所属会话的 ID
        created_at: 消息创建时间
    """

    model_config = ConfigDict(from_attributes=True)  # 允许从 ORM 对象创建

    id: str  # 消息唯一标识
    content: str  # 消息内容
    role: str  # 消息角色（user/assistant）
    conversation_id: str  # 所属会话 ID
    created_at: datetime  # 创建时间


class ConversationCreate(BaseModel):
    """
    会话创建模型

    用于创建新对话会话时的请求参数验证。

    Attributes:
        title: 会话标题，可选（不提供时可能自动根据首条消息生成）
        project_id: 关联项目的 ID，可选（用于将会话绑定到特定项目上下文）
    """

    title: Optional[str] = None  # 会话标题
    project_id: Optional[str] = None  # 关联项目 ID


class ConversationResponse(BaseModel):
    """
    会话响应模型

    用于 API 返回会话信息时的数据序列化。
    配置了 from_attributes=True 以支持从 ORM 模型直接转换。

    Attributes:
        id: 会话唯一标识（UUID 格式）
        title: 会话标题
        project_id: 关联项目的 ID
        created_at: 会话创建时间
    """

    model_config = ConfigDict(from_attributes=True)  # 允许从 ORM 对象创建

    id: str  # 会话唯一标识
    title: Optional[str]  # 会话标题
    project_id: Optional[str]  # 关联项目 ID
    created_at: datetime  # 创建时间


class ConversationListResponse(BaseModel):
    """
    会话列表响应模型

    用于 API 返回会话列表时的数据序列化，包含分页信息。

    Attributes:
        items: 会话响应对象的列表
        total: 符合条件的会话总数（用于前端分页计算）
    """

    items: List[ConversationResponse]  # 会话列表
    total: int  # 会话总数
