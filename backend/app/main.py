"""
DataMind 智能数据分析平台 - 主应用入口模块

本模块是 DataMind 后端服务的核心入口，基于 FastAPI 框架构建。
负责应用程序的初始化、中间件配置、路由注册和异常处理。

主要功能：
    1. 应用生命周期管理：启动时初始化日志和数据库，关闭时清理资源
    2. CORS 跨域配置：允许前端跨域访问 API
    3. 全局异常处理：统一处理自定义异常和未预期异常
    4. API 路由注册：挂载 v1 版本的所有 API 路由
    5. 健康检查：提供根路径和健康检查端点

技术栈：
    - FastAPI: 高性能异步 Web 框架
    - Uvicorn: ASGI 服务器
    - SQLite/PostgreSQL: 数据库（开发/生产）

启动方式：
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import settings
from app.database import engine, init_db
from app.api.v1 import api_router
from app.core import logger, AppException, exception_to_http_exception
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用程序生命周期管理器
    
    在应用启动时执行初始化操作，在应用关闭时执行清理操作。
    """
    setup_logging()
    logger.info("Starting DataMind application...")
    init_db()
    logger.info("Database initialized")
    yield
    logger.info("Shutting down DataMind application...")


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.app_name,
    description="DataMind - Intelligent Data Analysis Platform",
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 配置 CORS 跨域中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """自定义应用异常处理器"""
    logger.error(f"AppException: {exc.error_code} - {exc.message}")
    http_exc = exception_to_http_exception(exc)
    return JSONResponse(
        status_code=http_exc.status_code,
        content={"success": False, "message": exc.message, "error_code": exc.error_code}
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """通用异常处理器（兜底处理）"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "message": "Internal server error", "error_code": "SYS-001"}
    )


# ==================== API 路由注册 ====================
# 注册 v1 版本 API 路由，统一挂载在 /api 前缀下
app.include_router(api_router, prefix="/api")


@app.get("/", tags=["Root"])
async def root():
    """根路径端点 - 返回 API 基本信息"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", tags=["System"])
async def health():
    """健康检查端点"""
    return {"status": "healthy"}


# 直接运行本文件时启动开发服务器
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
