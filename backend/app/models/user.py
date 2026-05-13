"""
用户模型（User Model）

定义系统用户的数据结构，包括用户基本信息、认证信息和账户状态。
每个用户通过 UUID 作为主键进行唯一标识。

属性说明：
- id: 用户唯一标识（UUID 字符串），主键
- username: 用户名，唯一且不可为空，建立索引以加速查询
- email: 电子邮箱，唯一且不可为空，建立索引以加速查询
- password_hash: 密码哈希值（非明文存储），不可为空
- full_name: 用户全名，可选字段
- role: 用户角色，默认为 "user"（普通用户），可用于权限控制
- is_active: 账户是否激活，默认为 True
- created_at: 账户创建时间，由数据库服务器自动生成
- updated_at: 账户最后更新时间，在记录更新时自动刷新
"""

from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class User(Base):
    """用户模型类，映射到数据库中的 users 表"""

    __tablename__ = "users"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 用户名：唯一约束 + 索引，用于登录和展示
    username = Column(String, unique=True, index=True, nullable=False)
    # 电子邮箱：唯一约束 + 索引，用于通知和找回密码
    email = Column(String, unique=True, index=True, nullable=False)
    # 密码哈希值：存储经过加密算法处理后的密码，禁止明文存储
    password_hash = Column(String, nullable=False)
    # 用户全名：可选字段，用于界面展示
    full_name = Column(String)
    # 用户角色：默认为 "user"，可扩展为 "admin"、"analyst" 等
    role = Column(String, default="user")
    # 账户激活状态：True 表示账户正常可用，False 表示账户已被禁用
    is_active = Column(Boolean, default=True)
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间：每次更新记录时自动刷新为当前时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
