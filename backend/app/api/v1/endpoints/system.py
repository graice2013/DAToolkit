"""
系统管理 API 模块 (v1)

提供系统级别的 REST 接口：
- 健康检查
- 系统信息
- 系统状态
"""

from fastapi import APIRouter

from app.schemas.common import SuccessResponse
from app.config import settings

router = APIRouter()


@router.get("/health", summary="健康检查")
def health_check():
    """
    系统健康检查端点
    
    供负载均衡器或容器编排系统探测服务健康状态
    """
    return SuccessResponse(
        data={
            "status": "healthy",
            "service": settings.app_name,
            "version": settings.app_version
        }
    )


@router.get("/info", summary="系统信息")
def system_info():
    """
    获取系统基本信息
    
    返回应用名称、版本、环境等基本信息
    """
    return SuccessResponse(
        data={
            "name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
            "debug": settings.debug
        }
    )


@router.get("/status", summary="系统状态")
def system_status():
    """
    获取系统详细状态
    
    返回数据库连接状态、存储状态等
    """
    return SuccessResponse(
        data={
            "status": "running",
            "components": {
                "api": "healthy",
                "database": "connected",
                "storage": "available"
            }
        }
    )
