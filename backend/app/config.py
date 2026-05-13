"""
应用配置模块

本模块使用 pydantic-settings 从环境变量或 .env 文件中加载应用配置。
所有配置项均可在环境变量中覆盖，也可在项目根目录的 .env 文件中设置。

使用方式:
    from app.config import settings
    print(settings.app_name)
"""

from typing import Any, List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    应用配置类

    继承自 pydantic-settings 的 BaseSettings，自动从环境变量和 .env 文件中
    读取配置值。未设置的环境变量将使用此处定义的默认值。

    Attributes:
        app_name: 应用名称，默认为 "DataMind"
        version: 应用版本号，默认为 "1.0.0"
        debug: 是否开启调试模式，默认为 True
        api_prefix: API 路由前缀，默认为 "/api/v1"
        secret_key: JWT 签名密钥，生产环境必须修改
        algorithm: JWT 加密算法，默认为 "HS256"
        access_token_expire_minutes: 访问令牌过期时间（分钟），默认为 30
        refresh_token_expire_days: 刷新令牌过期时间（天），默认为 7
        database_url: 数据库连接字符串，默认使用 SQLite
        backend_cors_origins: 允许的跨域来源列表
        upload_dir: 文件上传目录路径
        max_upload_size: 最大上传文件大小（字节），默认为 100MB
        first_superuser_username: 初始超级管理员用户名
        first_superuser_password: 初始超级管理员密码
        first_superuser_email: 初始超级管理员邮箱
    """

    # pydantic-settings 配置：指定 .env 文件路径，且环境变量名区分大小写
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    # ==================== 应用基础配置 ====================
    app_name: str = "DataMind"                          # 应用名称
    app_version: str = "1.0.0"                          # 应用版本号
    debug: bool = True                                  # 调试模式开关
    environment: str = "development"                    # 运行环境
    api_prefix: str = "/api/v1"                         # API 路由前缀
    secret_key: str = "your-super-secret-key"           # JWT 签名密钥（生产环境务必修改）
    algorithm: str = "HS256"                            # JWT 加密算法

    # ==================== 安全认证配置 ====================
    access_token_expire_minutes: int = 30               # 访问令牌过期时间（分钟）
    refresh_token_expire_days: int = 7                  # 刷新令牌过期时间（天）

    # ==================== 数据库配置 ====================
    database_url: str = "sqlite:///./datamind.db"       # 数据库连接字符串

    # ==================== 跨域资源共享 (CORS) 配置 ====================
    backend_cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]  # 允许的跨域来源

    # ==================== 文件存储配置 ====================
    upload_dir: str = "./uploads"                       # 文件上传目录
    max_upload_size: int = 104857600                    # 最大上传文件大小（100MB = 104857600 字节）

    # ==================== 默认超级管理员配置 ====================
    first_superuser_username: str = "admin"             # 初始管理员用户名
    first_superuser_password: str = "admin123"          # 初始管理员密码
    first_superuser_email: str = "admin@example.com"    # 初始管理员邮箱


# 创建全局配置单例，整个应用通过导入此对象获取配置
settings = Settings()
