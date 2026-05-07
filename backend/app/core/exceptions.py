"""
Custom Exceptions for the Application
"""

from fastapi import HTTPException, status


class AppException(Exception):
    """Base exception for the application"""
    def __init__(self, message: str, error_code: str = "APP-000"):
        super().__init__(message)
        self.message = message
        self.error_code = error_code


class AuthenticationError(AppException):
    """Authentication related errors"""
    def __init__(self, message: str, error_code: str = "AUTH-001"):
        super().__init__(message, error_code)


class AuthorizationError(AppException):
    """Authorization related errors"""
    def __init__(self, message: str, error_code: str = "AUTH-002"):
        super().__init__(message, error_code)


class ResourceNotFoundError(AppException):
    """Resource not found errors"""
    def __init__(self, message: str, error_code: str = "RES-001"):
        super().__init__(message, error_code)


class ValidationError(AppException):
    """Validation errors"""
    def __init__(self, message: str, error_code: str = "VAL-001"):
        super().__init__(message, error_code)


class BusinessLogicError(AppException):
    """Business logic errors"""
    def __init__(self, message: str, error_code: str = "BUS-001"):
        super().__init__(message, error_code)


def exception_to_http_exception(exc: AppException) -> HTTPException:
    """Convert AppException to HTTPException"""
    status_code_map = {
        "AUTH-001": status.HTTP_401_UNAUTHORIZED,
        "AUTH-002": status.HTTP_403_FORBIDDEN,
        "RES-001": status.HTTP_404_NOT_FOUND,
        "VAL-001": status.HTTP_400_BAD_REQUEST,
        "BUS-001": status.HTTP_400_BAD_REQUEST,
    }
    
    status_code = status_code_map.get(exc.error_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
    return HTTPException(
        status_code=status_code,
        detail={"message": exc.message, "error_code": exc.error_code}
    )