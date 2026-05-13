"""
项目模型（Project Model）

定义数据分析项目的数据结构，每个项目归属于一个用户，
可包含多个数据集和分析任务。项目是组织数据分析工作的基本单元。

属性说明：
- id: 项目唯一标识（UUID 字符串），主键
- name: 项目名称，不可为空
- description: 项目描述，可选字段
- user_id: 所属用户的外键，关联 users 表的 id 字段
- visibility: 项目可见性，默认为 "private"（私有），可设为 "public"（公开）
- tags: 项目标签，以 JSON 格式存储，用于分类和筛选
- settings: 项目设置，以 JSON 格式存储，保存项目级别的配置信息
- created_at: 项目创建时间，由数据库服务器自动生成
- updated_at: 项目最后更新时间，在记录更新时自动刷新
"""

from sqlalchemy import Column, String, ForeignKey, JSON, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class Project(Base):
    """项目模型类，映射到数据库中的 projects 表"""

    __tablename__ = "projects"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 项目名称：必填字段，用于界面展示和搜索
    name = Column(String, nullable=False)
    # 项目描述：可选字段，用于详细说明项目内容和目标
    description = Column(String)
    # 所属用户外键：关联 users 表，表示该项目的创建者/所有者
    user_id = Column(String, ForeignKey("users.id"))
    # 可见性：默认 "private"（私有），可选 "public"（公开）或 "shared"（共享）
    visibility = Column(String, default="private")
    # 标签：JSON 数组格式，例如 ["销售", "季度报告", "2024"]
    tags = Column(JSON)
    # 项目设置：JSON 对象格式，保存项目级别的自定义配置
    settings = Column(JSON)
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间：每次更新记录时自动刷新为当前时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
