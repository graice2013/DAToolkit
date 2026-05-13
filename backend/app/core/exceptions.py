"""
自定义异常类模块

本模块定义了应用的异常类体系，所有自定义异常均继承自 AppException 基类。
提供了将应用异常转换为 FastAPI HTTP 异常的工具函数。

异常层级:
    Exception
        └── AppException (应用基础异常)
                ├── AuthenticationError (认证错误)
                ├── AuthorizationError (授权错误)
                ├── ResourceNotFoundError (资源未找到)
                ├── ValidationError (数据验证错误)
                └── BusinessLogicError (业务逻辑错误)

使用方式:
    from app.core.exceptions import AuthenticationError, exception_to_http_exception

    # 抛出自定义异常
    raise AuthenticationError("用户名或密码错误")

    # 转换为 HTTP 异常
    http_exc = exception_to_http_exception(exc)
"""

from fastapi import HTTPException, status


class AppException(Exception):
    """
    应用基础异常类

    所有自定义业务异常的基类，包含错误消息和错误码。
    可在业务逻辑中抛出，再通过 exception_to_http_exception 转换为 HTTP 响应。

    Attributes:
        message: 错误描述信息
        error_code: 错误编码，用于前端定位和处理特定错误
    """

    def __init__(self, message: str, error_code: str = "APP-000"):
        """
        初始化应用异常

        Args:
            message: 错误描述信息，会返回给前端展示
            error_code: 错误编码，默认为 "APP-000"（通用应用错误）
        """
        super().__init__(message)
        self.message = message        # 存储错误描述信息
        self.error_code = error_code  # 存储错误编码


class AuthenticationError(AppException):
    """
    认证错误

    当用户身份验证失败时抛出，例如：用户名或密码错误、令牌无效等。
    对应 HTTP 状态码 401 Unauthorized。

    Attributes:
        message: 错误描述信息
        error_code: 错误编码，默认为 "AUTH-001"
    """

    def __init__(self, message: str, error_code: str = "AUTH-001"):
        """
        初始化认证错误

        Args:
            message: 错误描述信息
            error_code: 错误编码，默认为 "AUTH-001"
        """
        super().__init__(message, error_code)


class AuthorizationError(AppException):
    """
    授权错误

    当用户已认证但无权执行某操作时抛出，例如：权限不足、角色不匹配等。
    对应 HTTP 状态码 403 Forbidden。

    Attributes:
        message: 错误描述信息
        error_code: 错误编码，默认为 "AUTH-002"
    """

    def __init__(self, message: str, error_code: str = "AUTH-002"):
        """
        初始化授权错误

        Args:
            message: 错误描述信息
            error_code: 错误编码，默认为 "AUTH-002"
        """
        super().__init__(message, error_code)


class ResourceNotFoundError(AppException):
    """
    资源未找到错误

    当请求的资源不存在时抛出，例如：用户不存在、数据集不存在等。
    对应 HTTP 状态码 404 Not Found。

    Attributes:
        message: 错误描述信息
        error_code: 错误编码，默认为 "RES-001"
    """

    def __init__(self, message: str, error_code: str = "RES-001"):
        """
        初始化资源未找到错误

        Args:
            message: 错误描述信息
            error_code: 错误编码，默认为 "RES-001"
        """
        super().__init__(message, error_code)


class ValidationError(AppException):
    """
    数据验证错误

    当请求数据不符合业务规则时抛出，例如：字段格式错误、必填字段缺失等。
    对应 HTTP 状态码 400 Bad Request。

    Attributes:
        message: 错误描述信息
        error_code: 错误编码，默认为 "VAL-001"
    """

    def __init__(self, message: str, error_code: str = "VAL-001"):
        """
        初始化数据验证错误

        Args:
            message: 错误描述信息
            error_code: 错误编码，默认为 "VAL-001"
        """
        super().__init__(message, error_code)


class BusinessLogicError(AppException):
    """
    业务逻辑错误

    当业务规则校验失败时抛出，例如：重复创建、状态不允许操作等。
    对应 HTTP 状态码 400 Bad Request。

    Attributes:
        message: 错误描述信息
        error_code: 错误编码，默认为 "BUS-001"
    """

    def __init__(self, message: str, error_code: str = "BUS-001"):
        """
        初始化业务逻辑错误

        Args:
            message: 错误描述信息
            error_code: 错误编码，默认为 "BUS-001"
        """
        super().__init__(message, error_code)


def exception_to_http_exception(exc: AppException) -> HTTPException:
    """
    将应用异常转换为 FastAPI HTTP 异常

    根据异常的错误码 (error_code) 映射到对应的 HTTP 状态码，
    生成包含错误详情的 HTTPException，供 FastAPI 异常处理器返回给客户端。

    错误码与 HTTP 状态码映射关系:
        - AUTH-001 -> 401 Unauthorized (认证失败)
        - AUTH-002 -> 403 Forbidden (授权失败)
        - RES-001  -> 404 Not Found (资源未找到)
        - VAL-001  -> 400 Bad Request (数据验证失败)
        - BUS-001  -> 400 Bad Request (业务逻辑错误)
        - 其他     -> 500 Internal Server Error (服务器内部错误)

    Args:
        exc: AppException 实例（或其子类实例）

    Returns:
        HTTPException: 包含对应状态码和错误详情的 FastAPI HTTP 异常

    示例:
        try:
            raise AuthenticationError("令牌已过期")
        except AppException as e:
            http_exc = exception_to_http_exception(e)
            raise http_exc
    """
    # 错误码到 HTTP 状态码的映射表
    status_code_map = {
        "AUTH-001": status.HTTP_401_UNAUTHORIZED,   # 认证失败 -> 401
        "AUTH-002": status.HTTP_403_FORBIDDEN,      # 授权失败 -> 403
        "RES-001": status.HTTP_404_NOT_FOUND,       # 资源未找到 -> 404
        "VAL-001": status.HTTP_400_BAD_REQUEST,     # 数据验证失败 -> 400
        "BUS-001": status.HTTP_400_BAD_REQUEST,     # 业务逻辑错误 -> 400
    }

    # 根据错误码查找对应的 HTTP 状态码，未找到则默认使用 500
    status_code = status_code_map.get(exc.error_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
    # 构造并返回 HTTPException，detail 中包含错误消息和错误码
    return HTTPException(
        status_code=status_code,
        detail={"message": exc.message, "error_code": exc.error_code}
    )
