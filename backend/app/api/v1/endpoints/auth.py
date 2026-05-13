"""
认证 API 模块 (v1)

提供用户认证相关的 REST 接口：
- 用户注册
- 用户登录
- 令牌刷新
- 获取当前用户信息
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

router = APIRouter()


@router.post("/register", response_model=SuccessResponse, summary="用户注册")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    注册新用户
    
    - **username**: 用户名（唯一）
    - **email**: 邮箱地址（唯一）
    - **password**: 密码
    """
    if UserService.get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    if UserService.get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    user = UserService.create_user(db, user_data)
    logger.info(f"User registered: {user.username}")
    
    return SuccessResponse(
        message="User created successfully",
        data={"user_id": user.id}
    )


@router.post("/login", response_model=SuccessResponse, summary="用户登录")
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录，获取访问令牌
    
    - **username**: 用户名
    - **password**: 密码
    
    返回包含 access_token 和 refresh_token
    """
    user = UserService.authenticate_user(db, login_data.username, login_data.password)
    if not user:
        logger.warning(f"Failed login attempt for username: {login_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})

    logger.info(f"User logged in: {user.username}")
    return SuccessResponse(
        data={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": UserResponse.model_validate(user).model_dump()
        }
    )


@router.post("/refresh", response_model=SuccessResponse, summary="刷新令牌")
def refresh_token(token_data: RefreshTokenRequest):
    """
    使用刷新令牌获取新的访问令牌
    
    - **refresh_token**: 刷新令牌
    """
    payload = verify_token(token_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id: str = payload.get("sub")
    new_access_token = create_access_token(data={"sub": user_id})

    return SuccessResponse(data={"access_token": new_access_token})


@router.get("/me", response_model=SuccessResponse, summary="获取当前用户")
def get_me(current_user: User = Depends(get_current_user)):
    """
    获取当前已认证用户的信息
    
    需要有效的访问令牌
    """
    return SuccessResponse(data=UserResponse.model_validate(current_user))
