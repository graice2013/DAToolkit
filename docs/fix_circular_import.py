"""
循环导入修复脚本

本脚本用于修复 DataMind 项目中的循环导入问题。
主要修改以下两个文件：
1. backend/app/core/__init__.py - 核心模块的导出定义
2. backend/app/core/dependencies.py - API路由依赖注入模块

循环导入问题背景：
- 在 Python 项目中，当两个或多个模块相互导入时，会产生循环导入错误
- 本脚本通过将延迟导入（在函数内部导入）应用到 dependencies.py 中来解决此问题
- 这样可以在模块加载时避免立即导入，从而打破循环依赖

使用方法：
    直接运行此脚本即可自动修复循环导入问题
    python fix_circular_import.py

作者：DataMind Team
"""

import os

# 切换到目标目录，确保文件写入到正确的位置
os.chdir('e:/dev/trae_projects/DAToolkit/backend/app/core')

# 定义 core/__init__.py 文件的内容
# 该文件导出核心模块的主要功能，包括安全、日志和异常处理
content1 = '''"""
Core Module

核心模块，提供项目的基础功能支持，包括：
- 安全相关：JWT令牌创建与验证、密码哈希与验证
- 日志记录：统一的日志处理器
- 异常处理：自定义应用异常类

使用示例：
    from app.core import create_access_token, logger, AppException
"""

from .security import (
    create_access_token,      # 创建访问令牌
    create_refresh_token,     # 创建刷新令牌
    verify_token,             # 验证令牌有效性
    verify_password,          # 验证密码
    get_password_hash         # 获取密码哈希值
)
from .logging import logger   # 日志记录器实例
from .exceptions import (
    AppException,             # 基础应用异常
    AuthenticationError,      # 认证错误（401）
    AuthorizationError,       # 授权错误（403）
    ResourceNotFoundError,    # 资源未找到错误（404）
    ValidationError,          # 数据验证错误（422）
    BusinessLogicError,       # 业务逻辑错误
    exception_to_http_exception  # 异常转换函数
)

# __all__ 定义了当使用 from app.core import * 时导出的名称列表
__all__ = [
    # 安全相关函数
    "create_access_token",
    "create_refresh_token",
    "verify_token",
    "verify_password",
    "get_password_hash",
    # 日志记录器
    "logger",
    # 异常类
    "AppException",
    "AuthenticationError",
    "AuthorizationError",
    "ResourceNotFoundError",
    "ValidationError",
    "BusinessLogicError",
    "exception_to_http_exception"
]
'''

# 写入 __init__.py 文件，使用 UTF-8 编码以支持中文
with open('__init__.py', 'w', encoding='utf-8') as f:
    f.write(content1)

# 输出成功信息
print('__init__.py updated successfully')

# 定义 dependencies.py 文件的内容
# 该文件包含 FastAPI 的依赖注入函数，用于获取当前用户、可选用户和数据库会话
content2 = '''"""
Dependencies for API Routes

API路由依赖注入模块

本模块提供 FastAPI 依赖注入函数，用于：
- 获取当前认证用户（必需）
- 获取当前认证用户（可选）
- 获取数据库会话

使用示例：
    @router.get("/items")
    def get_items(db: Session = Depends(get_db_session), user = Depends(get_current_user)):
        ...
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import verify_token

# 创建 HTTPBearer 安全方案，用于从请求头中提取 Bearer Token
security = HTTPBearer()


async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        db: Session = Depends(get_db)
):
    """
    获取当前认证用户（必需）

    从请求头中提取 JWT 令牌，验证其有效性，并返回对应的用户对象。
    如果令牌无效或用户不存在，将抛出 HTTP 401 异常。

    Args:
        credentials: HTTP 认证凭证，包含 Bearer Token
        db: 数据库会话对象

    Returns:
        User: 当前认证的用户对象

    Raises:
        HTTPException: 401 未授权，当令牌无效或用户不存在时

    注意：
        使用延迟导入（在函数内部导入）来避免循环导入问题
    """
    # 延迟导入以避免循环导入
    from app.services.user_service import UserService
    from app.core import AuthenticationError

    try:
        # 验证令牌并获取载荷（payload）
        payload = verify_token(credentials.credentials)
        if payload is None:
            raise AuthenticationError("Invalid token")

        # 从载荷中提取用户 ID（sub 是 JWT 标准中的主题声明）
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Invalid token")

        # 根据用户 ID 从数据库查询用户
        user = UserService.get_user_by_id(db, user_id=user_id)
        if user is None:
            raise AuthenticationError("User not found")

        return user
    except AuthenticationError as e:
        # 将应用异常转换为 HTTP 异常返回给客户端
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": e.message, "error_code": e.error_code},
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_optional_user(
        credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
        db: Session = Depends(get_db)
):
    """
    获取当前认证用户（可选）

    从请求头中提取 JWT 令牌，验证其有效性，并返回对应的用户对象。
    与 get_current_user 不同，此函数在认证失败时返回 None 而不是抛出异常。
    适用于某些接口既支持认证用户也支持匿名访问的场景。

    Args:
        credentials: HTTP 认证凭证，包含 Bearer Token，可能为 None
        db: 数据库会话对象

    Returns:
        User | None: 当前认证的用户对象，如果未认证则返回 None

    注意：
        使用延迟导入（在函数内部导入）来避免循环导入问题
    """
    # 延迟导入以避免循环导入
    from app.services.user_service import UserService

    # 如果没有提供凭证，直接返回 None
    if not credentials:
        return None

    try:
        # 验证令牌
        payload = verify_token(credentials.credentials)
        if payload is None:
            return None

        # 提取用户 ID
        user_id: str = payload.get("sub")
        if user_id is None:
            return None

        # 查询用户
        user = UserService.get_user_by_id(db, user_id=user_id)
        return user
    except Exception:
        # 任何异常都返回 None，不抛出错误
        return None


def get_db_session(db: Session = Depends(get_db)) -> Session:
    """
    获取数据库会话

    简单的依赖注入函数，直接返回数据库会话对象。
    主要用于在路由函数中注入数据库会话。

    Args:
        db: 数据库会话对象，由 get_db 提供

    Returns:
        Session: 数据库会话对象

    使用示例：
        @router.get("/items")
        def get_items(db: Session = Depends(get_db_session)):
            return db.query(Item).all()
    """
    return db
'''

# 写入 dependencies.py 文件
with open('dependencies.py', 'w', encoding='utf-8') as f:
    f.write(content2)

# 输出完成信息
print('dependencies.py updated successfully')
print('All files updated!')
