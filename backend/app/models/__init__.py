"""
数据模型模块（models）

本模块定义了 DataMind 智能数据分析平台的所有数据库模型，
基于 SQLAlchemy ORM 实现，支持 SQLite（开发环境）和 PostgreSQL（生产环境）。

包含的模型：
- User: 用户模型
- Project: 项目模型
- Dataset: 数据集模型
- Analysis: 分析任务模型
- Report: 报告模型
- ChatConversation: 聊天会话模型
- ChatMessage: 聊天消息模型
"""

from app.models.user import User
from app.models.project import Project
from app.models.dataset import Dataset
from app.models.analysis import Analysis
from app.models.report import Report
from app.models.chat import ChatConversation, ChatMessage

__all__ = [
    "User",
    "Project",
    "Dataset",
    "Analysis",
    "Report",
    "ChatConversation",
    "ChatMessage",
]
