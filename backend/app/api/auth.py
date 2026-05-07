"""
Authentication API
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

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=SuccessResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register New User"""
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


@router.post("/login", response_model=SuccessResponse)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Login User"""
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


@router.post("/refresh", response_model=SuccessResponse)
def refresh_token(token_data: RefreshTokenRequest):
    """Refresh Access Token"""
    payload = verify_token(token_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id: str = payload.get("sub")
    new_access_token = create_access_token(data={"sub": user_id})

    return SuccessResponse(
        data={"access_token": new_access_token}
    )


@router.get("/me", response_model=SuccessResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get Current User Info"""
    return SuccessResponse(data=UserResponse.model_validate(current_user))