"""
API 路由依赖注入模块

本模块提供 FastAPI 路由的公共依赖函数，用于从 HTTP 请求中提取和验证用户身份。
主要功能包括：获取当前认证用户、获取可选用户、获取数据库会话。

使用方式:
    from app.core.dependencies import get_current_user, get_optional_user, get_db_session

    @app.get("/me")
    async def get_my_profile(user=Depends(get_current_user)):
        return user

    @app.get("/public-data")
    async def get_public_data(user=Depends(get_optional_user)):
        # user 可能为 None（未登录用户）
        ...
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials  # Bearer Token 认证方案
from sqlalchemy.orm import Session
from app.database import get_db              # 数据库会话依赖
from app.core.security import verify_token   # JWT 令牌验证函数

# 创建 HTTP Bearer 安全方案实例，用于从请求头中提取 Authorization: Bearer <token>
security = HTTPBearer()


async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        db: Session = Depends(get_db)
):
    """
    获取当前认证用户（必需登录）

    从 HTTP 请求头中提取 Bearer Token，验证令牌有效性，
    并根据令牌中的用户 ID 从数据库查询用户信息。
    如果认证失败，抛出 HTTP 401 异常。

    此函数用作 FastAPI 路由的依赖注入，确保只有已认证用户才能访问对应路由。

    Args:
        credentials: FastAPI 自动从 Authorization 头中提取的 Bearer Token 凭证
        db: FastAPI 自动注入的数据库会话

    Returns:
        User: 当前认证用户的 ORM 模型对象

    Raises:
        HTTPException: 令牌无效或用户不存在时，抛出 401 Unauthorized 异常

    示例:
        @app.get("/profile")
        async def get_profile(user=Depends(get_current_user)):
            return {"username": user.username}
    """
    # 延迟导入，避免循环依赖问题
    from app.services.user_service import UserService
    from app.core import AuthenticationError

    try:
        # 验证 JWT 令牌，获取令牌载荷
        payload = verify_token(credentials.credentials)
        if payload is None:
            raise AuthenticationError("无效的令牌")  # 令牌验证失败

        # 从令牌载荷中提取用户 ID（"sub" 是 JWT 标准声明，表示 subject）
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("无效的令牌")  # 令牌中缺少用户 ID

        # 根据用户 ID 从数据库查询用户
        user = UserService.get_user_by_id(db, user_id=user_id)
        if user is None:
            raise AuthenticationError("用户不存在")  # 用户已被删除或不存在

        return user
    except AuthenticationError as e:
        # 将认证错误转换为 HTTP 401 响应
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": e.message, "error_code": e.error_code},
            headers={"WWW-Authenticate": "Bearer"},  # HTTP 认证头，提示客户端使用 Bearer 方式
        )


async def get_optional_user(
        credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
        db: Session = Depends(get_db)
):
    """
    获取可选的当前用户（允许未登录）

    与 get_current_user 类似，但如果用户未提供令牌或令牌无效，
    不会抛出异常，而是返回 None。适用于同时支持登录和未登录用户的路由。

    Args:
        credentials: FastAPI 自动从 Authorization 头中提取的 Bearer Token 凭证（可选）
        db: FastAPI 自动注入的数据库会话

    Returns:
        Optional[User]: 认证成功返回用户对象；未登录或认证失败返回 None

    示例:
        @app.get("/articles")
        async def list_articles(user=Depends(get_optional_user)):
            if user:
                return get_personalized_articles(user.id)
            return get_public_articles()
    """
    # 延迟导入，避免循环依赖问题
    from app.services.user_service import UserService

    # 未提供认证凭证，直接返回 None
    if not credentials:
        return None

    try:
        # 验证 JWT 令牌
        payload = verify_token(credentials.credentials)
        if payload is None:
            return None  # 令牌无效，静默返回 None

        # 提取用户 ID
        user_id: str = payload.get("sub")
        if user_id is None:
            return None  # 令牌中缺少用户 ID，静默返回 None

        # 查询用户
        user = UserService.get_user_by_id(db, user_id=user_id)
        return user  # 用户存在则返回用户对象，不存在则返回 None
    except Exception:
        # 任何异常都静默处理，返回 None
        return None


def get_db_session(db: Session = Depends(get_db)) -> Session:
    """
    获取数据库会话的简单包装函数

    对 get_db 的简单封装，提供一个语义更明确的依赖注入入口。
    可在路由中通过 Depends(get_db_session) 获取数据库会话。

    Args:
        db: FastAPI 通过 get_db 依赖自动注入的数据库会话

    Returns:
        Session: SQLAlchemy 数据库会话对象

    示例:
        @app.get("/items")
        async def list_items(db: Session = Depends(get_db_session)):
            items = db.query(Item).all()
            return items
    """
    return db
