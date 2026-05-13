"""
认证授权数据模式（Auth Schemas）
================================

本模块定义了用户认证和授权相关的 Pydantic 数据模型，
用于登录验证和令牌刷新的请求参数校验。

包含的模型：
- LoginRequest: 用户登录请求模型
- RefreshTokenRequest: 令牌刷新请求模型
"""

from pydantic import BaseModel
from typing import Optional


class LoginRequest(BaseModel):
    """
    登录请求模型

    用于用户登录时的请求参数验证。

    Attributes:
        username: 用户名，必填
        password: 用户密码，必填
    """

    username: str  # 用户名
    password: str  # 密码


class RefreshTokenRequest(BaseModel):
    """
    令牌刷新请求模型

    用于刷新访问令牌（Access Token）时的请求参数验证。
    客户端在访问令牌过期后，使用刷新令牌获取新的访问令牌。

    Attributes:
        refresh_token: 刷新令牌字符串，必填
    """

    refresh_token: str  # 刷新令牌
