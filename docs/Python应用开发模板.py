"""
DataMind Backend - FastAPI Application
Main Application Entry Point

模块说明：
本模块是DataMind智能数据分析平台的后端主入口文件。
基于FastAPI框架构建，提供RESTful API服务。
主要功能包括：
1. FastAPI应用实例的创建和配置
2. CORS跨域中间件配置
3. 全局异常处理
4. 请求处理时间统计中间件
5. 基础API端点定义（根路径、健康检查、API版本信息）
6. API路由注册

作者：DataMind Team
创建日期：2024
"""

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
from typing import Optional

from app.config import settings
from app.database import engine, Base
from app.core.exceptions import DataMindException


# =============================================================================
# FastAPI应用实例创建
# =============================================================================

app = FastAPI(
    title=settings.APP_NAME,           # 应用名称，从配置文件中读取
    version=settings.APP_VERSION,      # 应用版本号
    description="智能数据分析平台后端API"  # 应用描述信息
)


# =============================================================================
# 中间件配置
# =============================================================================

# CORS跨域资源共享中间件配置
# 允许前端应用从不同域名访问API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # 允许所有来源访问（生产环境应限制为特定域名）
    allow_credentials=True,    # 允许携带凭证（如Cookie）
    allow_methods=["*"],       # 允许所有HTTP方法（GET, POST, PUT, DELETE等）
    allow_headers=["*"],       # 允许所有请求头
)


# =============================================================================
# 异常处理
# =============================================================================

@app.exception_handler(DataMindException)
async def datamind_exception_handler(request: Request, exc: DataMindException):
    """
    自定义异常处理器
    
    功能说明：
    捕获并处理应用中抛出的DataMindException自定义异常，
    将异常信息转换为统一的JSON响应格式返回给客户端。
    
    参数说明：
        request (Request): FastAPI请求对象，包含请求的完整信息
        exc (DataMindException): 捕获到的自定义异常实例，包含错误码和错误信息
    
    返回值：
        JSONResponse: 包含错误信息的JSON响应对象
        - success: 操作是否成功（始终为False）
        - error.code: 错误代码
        - error.message: 错误描述信息
    """
    return JSONResponse(
        status_code=400,  # HTTP状态码设为400（客户端错误）
        content={
            "success": False,
            "error": {
                "code": exc.code,      # 从异常对象获取错误代码
                "message": exc.message  # 从异常对象获取错误信息
            }
        }
    )


# =============================================================================
# 自定义中间件
# =============================================================================

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    HTTP请求处理时间统计中间件
    
    功能说明：
    为每个HTTP请求计算处理时间，并将结果添加到响应头中。
    便于性能监控和调试。
    
    参数说明：
        request (Request): FastAPI请求对象
        call_next: 下一个中间件或路由处理函数的调用函数
    
    返回值：
        Response: 添加了X-Process-Time响应头的HTTP响应对象
    
    工作流程：
    1. 记录请求开始时间
    2. 调用下一个处理函数获取响应
    3. 计算处理耗时（毫秒）
    4. 将耗时添加到响应头
    """
    # 记录请求开始处理的时间戳
    start_time = datetime.now()
    
    # 调用下一个中间件或路由处理函数，获取响应对象
    response = await call_next(request)
    
    # 计算处理耗时，转换为毫秒（保留2位小数）
    process_time = (datetime.now() - start_time).total_seconds() * 1000
    
    # 将处理时间添加到响应头，格式为 "X-Process-Time: 123.45ms"
    response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
    
    return response


# =============================================================================
# API端点定义
# =============================================================================

@app.get("/")
async def root():
    """
    根路径端点
    
    功能说明：
    应用根路径（/）的GET端点，返回应用的基本信息。
    可用于验证服务是否正常运行。
    
    返回值：
        dict: 包含以下字段的字典
        - name: 应用名称
        - version: 应用版本
        - status: 服务状态
        - timestamp: 当前时间戳（ISO格式）
    """
    return {
        "name": settings.APP_NAME,           # 应用名称
        "version": settings.APP_VERSION,     # 应用版本
        "status": "running",                  # 运行状态
        "timestamp": datetime.now().isoformat()  # 当前时间戳（ISO 8601格式）
    }


@app.get("/health")
async def health_check():
    """
    健康检查端点
    
    功能说明：
    用于监控服务健康状态的端点，通常被负载均衡器或监控系统调用。
    返回简单的健康状态信息。
    
    返回值：
        dict: 包含以下字段的字典
        - status: 健康状态（"healthy"表示正常）
        - timestamp: 检查时间戳
    """
    return {
        "status": "healthy",                  # 健康状态
        "timestamp": datetime.now().isoformat()  # 检查时间
    }


@app.get("/api/v1")
async def api_v1():
    """
    API v1版本根端点
    
    功能说明：
    API第一版本的入口端点，返回版本信息和所有可用端点的路径。
    帮助客户端发现和了解API结构。
    
    返回值：
        dict: 包含版本信息和端点列表的字典
        - version: API版本号
        - endpoints: 各功能模块的端点路径
          * auth: 认证相关接口
          * users: 用户管理接口
          * projects: 项目管理接口
          * datasets: 数据集管理接口
          * analyses: 数据分析接口
          * visualization: 数据可视化接口
          * reports: 报告生成接口
          * chat: 智能对话接口
    """
    return {
        "version": "1.0",  # API版本号
        "endpoints": {
            "auth": "/api/v1/auth",              # 认证模块
            "users": "/api/v1/users",            # 用户模块
            "projects": "/api/v1/projects",      # 项目模块
            "datasets": "/api/v1/datasets",      # 数据集模块
            "analyses": "/api/v1/analyses",      # 分析模块
            "visualization": "/api/v1/visualization",  # 可视化模块
            "reports": "/api/v1/reports",        # 报告模块
            "chat": "/api/v1/chat"               # 对话模块
        }
    }


# =============================================================================
# 路由注册
# =============================================================================

# 导入API v1版本的路由模块
from app.api.v1 import router as api_v1_router

# 将v1版本的路由注册到应用，所有端点前缀为 /api/v1
# 例如：router中定义的 /users 端点将变为 /api/v1/users
app.include_router(api_v1_router, prefix="/api/v1")


# =============================================================================
# 应用入口
# =============================================================================

if __name__ == "__main__":
    # 当直接运行此文件时，使用uvicorn启动开发服务器
    import uvicorn
    
    # 启动参数说明：
    # - app: FastAPI应用实例
    # - host: 监听地址，"0.0.0.0"表示监听所有网络接口
    # - port: 监听端口，默认8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
