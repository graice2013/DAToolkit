"""
用户认证 API（Authentication API）

本模块提供用户认证相关的 REST 接口，包括用户注册、登录、令牌刷新和获取当前用户信息。
所有接口均以 /auth 为路由前缀。

接口列表：
- POST /auth/register    - 注册新用户
- POST /auth/login       - 用户登录，获取访问令牌
- POST /auth/refresh     - 刷新访问令牌
- GET  /auth/me          - 获取当前已认证用户的信息
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import LoginRequest, RefreshTokenRequest
from app.schemas.user import UserCreate, UserResponse
from app.schemas.common import SuccessResponse
from app.services.user_service import UserService
from app.core.security import create_access_token, create_refresh_token, verify_token
from app.api.deps import get_current_user
from app.models.user import User
from app.core import logger

# 创建认证路由器，所有路由以 /auth 为前缀，标签为 "Authentication"
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=SuccessResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    注册新用户

    HTTP 方法: POST
    路径: /auth/register
    请求体参数（UserCreate）:
        - username: str  - 用户名（必填，唯一）
        - email: str     - 邮箱地址（必填，唯一）
        - password: str  - 密码（必填）
    返回值:
        - SuccessResponse 包含 message 和 data（含 user_id）
    异常:
        - 400: 用户名或邮箱已被注册
    """
    # 检查用户名是否已存在
    if UserService.get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    # 检查邮箱是否已存在
    if UserService.get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # 创建新用户
    user = UserService.create_user(db, user_data)
    logger.info(f"User registered: {user.username}")
    return SuccessResponse(
        message="User created successfully",
        data={"user_id": user.id}
    )


@router.post("/login", response_model=SuccessResponse)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录

    HTTP 方法: POST
    路径: /auth/login
    请求体参数（LoginRequest）:
        - username: str - 用户名
        - password: str - 密码
    返回值:
        - SuccessResponse 包含 data（access_token, refresh_token, token_type, user）
    异常:
        - 401: 用户名或密码错误
    """
    # 验证用户凭据
    user = UserService.authenticate_user(db, login_data.username, login_data.password)
    if not user:
        logger.warning(f"Failed login attempt for username: {login_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    # 生成访问令牌和刷新令牌，令牌载荷中包含用户ID（sub 字段）
    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})

    logger.info(f"User logged in: {user.username}")
    return SuccessResponse(
        data={
            "access_token": access_token,       # 访问令牌，用于接口鉴权
            "refresh_token": refresh_token,      # 刷新令牌，用于获取新的访问令牌
            "token_type": "bearer",              # 令牌类型
            "user": UserResponse.model_validate(user).model_dump()  # 用户信息
        }
    )


@router.post("/refresh", response_model=SuccessResponse)
def refresh_token(token_data: RefreshTokenRequest):
    """
    刷新访问令牌

    HTTP 方法: POST
    路径: /auth/refresh
    请求体参数（RefreshTokenRequest）:
        - refresh_token: str - 刷新令牌
    返回值:
        - SuccessResponse 包含 data（新的 access_token）
    异常:
        - 401: 刷新令牌无效或类型不正确
    """
    # 验证刷新令牌的有效性和类型
    payload = verify_token(token_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # 从令牌载荷中提取用户ID，生成新的访问令牌
    user_id: str = payload.get("sub")
    new_access_token = create_access_token(data={"sub": user_id})

    return SuccessResponse(
        data={"access_token": new_access_token}
    )


@router.get("/me", response_model=SuccessResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    获取当前已认证用户的信息

    HTTP 方法: GET
    路径: /auth/me
    请求头:
        - Authorization: Bearer <access_token>
    返回值:
        - SuccessResponse 包含 data（用户信息 UserResponse）
    依赖:
        - 需要有效的访问令牌（通过 get_current_user 依赖注入验证）
    """
    return SuccessResponse(data=UserResponse.model_validate(current_user))
