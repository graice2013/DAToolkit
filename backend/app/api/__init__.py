"""
API 路由包（API Routes Package）

本模块是 DataMind 平台 API 路由的顶层包，负责统一导入和暴露所有子路由模块。
所有 API 路由均通过 FastAPI 的 APIRouter 机制进行组织，并在主应用（main.py）中注册。

子模块说明：
- auth: 用户认证相关接口（注册、登录、令牌刷新、获取当前用户信息）
- projects: 项目管理接口（项目的增删改查）
- datasets: 数据集管理接口（数据集上传、预览、增删改查）
- analysis: 数据分析接口（分析任务的创建、执行、结果导出与图表生成）
- chat: 智能对话接口（会话管理、消息收发）
"""

# 导入所有子路由模块
from app.api import auth, projects, datasets, analysis, chat

# 定义公开接口，允许外部通过 from app.api import auth 等方式导入
__all__ = ["auth", "projects", "datasets", "analysis", "chat"]
