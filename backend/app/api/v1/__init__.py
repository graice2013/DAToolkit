"""
DataMind API v1 路由模块

本模块聚合所有 v1 版本的 API 路由，统一挂载到 /api/v1 前缀下。

路由结构:
    /api/v1/auth        - 认证相关接口
    /api/v1/projects    - 项目管理接口
    /api/v1/datasets    - 数据集管理接口
    /api/v1/analysis    - 数据分析接口
    /api/v1/chat        - AI 对话接口
    /api/v1/reports     - 报告生成接口
    /api/v1/charts      - 图表生成接口
    /api/v1/system      - 系统管理接口
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, projects, datasets, analysis, chat, reports, charts, system

# 创建 v1 版本主路由
api_router = APIRouter(prefix="/v1")

# 注册各模块路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(projects.router, prefix="/projects", tags=["项目管理"])
api_router.include_router(datasets.router, prefix="/datasets", tags=["数据集"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["数据分析"])
api_router.include_router(chat.router, prefix="/chat", tags=["AI对话"])
api_router.include_router(reports.router, prefix="/reports", tags=["报告"])
api_router.include_router(charts.router, prefix="/charts", tags=["图表"])
api_router.include_router(system.router, prefix="/system", tags=["系统"])
