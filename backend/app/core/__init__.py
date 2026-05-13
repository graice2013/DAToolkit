"""
核心模块 (core)

本模块是应用的核心功能包，统一导出安全认证、日志、异常处理等核心工具。
其他模块可通过以下方式导入核心功能:

    from app.core import create_access_token, logger, AppException

子模块:
    - security: JWT 令牌创建/验证、密码哈希等安全工具
    - logging: 日志配置与全局日志器
    - exceptions: 自定义异常类体系
"""

# 从安全模块导出令牌和密码相关工具函数
from .security import (
    create_access_token,   # 创建 JWT 访问令牌
    create_refresh_token,  # 创建 JWT 刷新令牌
    verify_token,          # 验证 JWT 令牌有效性
    verify_password,       # 验证明文密码与哈希密码是否匹配
    get_password_hash      # 对明文密码进行哈希处理
)

# 从日志模块导出全局日志器
from .logging import logger  # 全局日志记录器实例

# 从异常模块导出自定义异常类和转换函数
from .exceptions import (
    AppException,                  # 应用基础异常类
    AuthenticationError,           # 认证错误（如登录失败）
    AuthorizationError,            # 授权错误（如权限不足）
    ResourceNotFoundError,         # 资源未找到错误
    ValidationError,               # 数据验证错误
    BusinessLogicError,            # 业务逻辑错误
    exception_to_http_exception    # 将应用异常转换为 HTTP 异常
)

# 定义公开接口列表，控制 from app.core import * 时导出的符号
__all__ = [
    "create_access_token",
    "create_refresh_token",
    "verify_token",
    "verify_password",
    "get_password_hash",
    "logger",
    "AppException",
    "AuthenticationError",
    "AuthorizationError",
    "ResourceNotFoundError",
    "ValidationError",
    "BusinessLogicError",
    "exception_to_http_exception"
]
