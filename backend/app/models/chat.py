"""
聊天模型（Chat Models）

定义智能对话功能的数据结构，包含两个模型：
- ChatConversation: 聊天会话，代表一次完整的对话上下文
- ChatMessage: 聊天消息，代表会话中的单条消息

会话与消息为一对多关系：一个会话包含多条消息。
每个会话归属于一个用户，并可选关联一个项目，用于项目上下文内的数据分析对话。

ChatConversation 属性说明：
- id: 会话唯一标识（UUID 字符串），主键
- user_id: 所属用户的外键，关联 users 表的 id 字段
- project_id: 关联项目的外键，关联 projects 表的 id 字段（可选）
- title: 会话标题，用于界面展示
- context: 会话上下文，以 JSON 格式存储对话的系统提示和背景信息
- created_at: 会话创建时间，由数据库服务器自动生成
- updated_at: 会话最后更新时间，在记录更新时自动刷新

ChatMessage 属性说明：
- id: 消息唯一标识（UUID 字符串），主键
- conversation_id: 所属会话的外键，关联 chat_conversations 表的 id 字段
- role: 消息角色（如 "user" 用户消息、"assistant" AI 助手回复、"system" 系统消息），不可为空
- content: 消息内容（文本），不可为空
- msg_metadata: 消息元数据，以 JSON 格式存储附加信息（如引用的数据集、分析结果等）
- created_at: 消息创建时间，由数据库服务器自动生成
"""

from sqlalchemy import Column, String, ForeignKey, JSON, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class ChatConversation(Base):
    """聊天会话模型类，映射到数据库中的 chat_conversations 表"""

    __tablename__ = "chat_conversations"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 所属用户外键：关联 users 表，表示该会话的创建者
    user_id = Column(String, ForeignKey("users.id"))
    # 关联项目外键：关联 projects 表，表示该会话所处的项目上下文（可选）
    project_id = Column(String, ForeignKey("projects.id"))
    # 会话标题：用于在会话列表中展示，可由用户自定义或自动生成
    title = Column(String)
    # 会话上下文：JSON 对象，存储系统提示词、对话背景和持久化的上下文信息
    context = Column(JSON)
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间：每次更新记录时自动刷新为当前时间（如新消息加入时）
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class ChatMessage(Base):
    """聊天消息模型类，映射到数据库中的 chat_messages 表"""

    __tablename__ = "chat_messages"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 所属会话外键：关联 chat_conversations 表，表示该消息属于哪个会话
    conversation_id = Column(String, ForeignKey("chat_conversations.id"))
    # 消息角色：标识消息的发送方，"user"（用户）、"assistant"（AI 助手）、"system"（系统）
    role = Column(String, nullable=False)
    # 消息内容：文本格式的消息正文
    content = Column(String, nullable=False)
    # 消息元数据：JSON 对象，存储附加信息（如引用的数据集 ID、关联的分析结果、消息类型标记等）
    msg_metadata = Column(JSON)
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
