"""
安全认证工具模块

本模块提供 JWT 令牌的创建与验证、密码哈希与验证等安全相关功能。
基于 python-jose 库实现 JWT，基于 passlib 库实现密码哈希。

使用方式:
    from app.core.security import create_access_token, verify_password, get_password_hash

    # 创建访问令牌
    token = create_access_token(data={"sub": "user_id_123"})

    # 密码哈希
    hashed = get_password_hash("my_password")

    # 验证密码
    is_valid = verify_password("my_password", hashed)
"""

from datetime import datetime, timedelta
from typing import Optional, Any
from jose import JWTError, jwt                    # python-jose: JWT 令牌编解码库
from passlib.context import CryptContext          # passlib: 密码哈希上下文
from app.config import settings                   # 导入全局配置

# 创建密码哈希上下文，使用 bcrypt 算法，deprecated="auto" 表示自动处理已弃用的哈希方案
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    创建 JWT 访问令牌

    将用户数据编码为 JWT 访问令牌，用于 API 请求的身份认证。
    令牌中包含过期时间 (exp) 和令牌类型 (type=access)。

    Args:
        data: 要编码到令牌中的数据字典，通常包含 "sub"（用户ID）等声明
        expires_delta: 令牌有效期时间增量。如果为 None，则使用配置中的默认值

    Returns:
        str: 编码后的 JWT 访问令牌字符串

    示例:
        token = create_access_token(data={"sub": "user_123"})
        token = create_access_token(data={"sub": "user_123"}, expires_delta=timedelta(hours=1))
    """
    to_encode = data.copy()  # 复制原始数据，避免修改传入的字典
    # 计算过期时间：使用传入的 expires_delta 或配置中的默认过期时间
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode.update({"exp": expire, "type": "access"})  # 添加过期时间和令牌类型声明
    # 使用配置中的密钥和算法对数据进行 JWT 编码
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    创建 JWT 刷新令牌

    将用户数据编码为 JWT 刷新令牌，用于在访问令牌过期后获取新的访问令牌。
    刷新令牌的有效期通常比访问令牌长。

    Args:
        data: 要编码到令牌中的数据字典，通常包含 "sub"（用户ID）等声明

    Returns:
        str: 编码后的 JWT 刷新令牌字符串

    示例:
        refresh_token = create_refresh_token(data={"sub": "user_123"})
    """
    to_encode = data.copy()  # 复制原始数据，避免修改传入的字典
    # 刷新令牌使用配置中的默认刷新过期时间（天数）
    expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})  # 添加过期时间和令牌类型声明
    # 使用配置中的密钥和算法对数据进行 JWT 编码
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """
    验证 JWT 令牌的有效性

    解码并验证 JWT 令牌的签名和过期时间。
    如果令牌无效或已过期，返回 None。

    Args:
        token: 待验证的 JWT 令牌字符串

    Returns:
        Optional[dict]: 验证成功返回令牌载荷（payload）字典；验证失败返回 None

    示例:
        payload = verify_token("eyJhbGciOiJIUzI1NiIs...")
        if payload:
            user_id = payload.get("sub")
    """
    try:
        # 使用配置中的密钥和算法解码令牌，自动验证签名和过期时间
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        # 令牌无效（签名错误、格式错误、已过期等），返回 None
        return None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证明文密码与哈希密码是否匹配

    使用 bcrypt 算法比对明文密码和存储的哈希密码。

    Args:
        plain_password: 用户输入的明文密码
        hashed_password: 数据库中存储的哈希密码

    Returns:
        bool: 密码匹配返回 True，不匹配返回 False

    示例:
        is_valid = verify_password("user_input_password", stored_hashed_password)
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    对明文密码进行哈希处理

    使用 bcrypt 算法对密码进行单向哈希，返回哈希后的密码字符串。
    哈希结果包含盐值，每次调用都会产生不同的结果。

    Args:
        password: 待哈希的明文密码

    Returns:
        str: bcrypt 哈希后的密码字符串

    示例:
        hashed_password = get_password_hash("my_secure_password")
        # 输出类似: $2b$12$LJ3m4ys3Lk0...
    """
    return pwd_context.hash(password)
