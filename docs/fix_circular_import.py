import os

os.chdir('e:/dev/trae_projects/DAToolkit/backend/app/core')

content1 = '''"""
Core Module
"""

from .security import (
    create_access_token,
    create_refresh_token,
    verify_token,
    verify_password,
    get_password_hash
)
from .logging import logger
from .exceptions import (
    AppException,
    AuthenticationError,
    AuthorizationError,
    ResourceNotFoundError,
    ValidationError,
    BusinessLogicError,
    exception_to_http_exception
)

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
'''

with open('__init__.py', 'w', encoding='utf-8') as f:
    f.write(content1)

print('__init__.py updated successfully')

content2 = '''"""
Dependencies for API Routes
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import verify_token

security = HTTPBearer()


async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        db: Session = Depends(get_db)
):
    from app.services.user_service import UserService
    from app.core import AuthenticationError

    try:
        payload = verify_token(credentials.credentials)
        if payload is None:
            raise AuthenticationError("Invalid token")

        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Invalid token")

        user = UserService.get_user_by_id(db, user_id=user_id)
        if user is None:
            raise AuthenticationError("User not found")

        return user
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": e.message, "error_code": e.error_code},
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_optional_user(
        credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
        db: Session = Depends(get_db)
):
    from app.services.user_service import UserService

    if not credentials:
        return None

    try:
        payload = verify_token(credentials.credentials)
        if payload is None:
            return None

        user_id: str = payload.get("sub")
        if user_id is None:
            return None

        user = UserService.get_user_by_id(db, user_id=user_id)
        return user
    except Exception:
        return None


def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db
'''

with open('dependencies.py', 'w', encoding='utf-8') as f:
    f.write(content2)

print('dependencies.py updated successfully')
print('All files updated!')