"""
数据集模型（Dataset Model）

定义数据集的数据结构，每个数据集归属于一个项目，
记录了上传文件的元信息以及解析后的数据概要。
数据集是数据分析操作的数据来源。

属性说明：
- id: 数据集唯一标识（UUID 字符串），主键
- name: 数据集名称，不可为空
- description: 数据集描述，可选字段
- project_id: 所属项目的外键，关联 projects 表的 id 字段
- file_path: 文件存储路径，指向服务器上的实际文件位置
- file_type: 文件类型（如 csv、excel、json 等）
- file_size: 文件大小（字节）
- row_count: 数据行数，文件解析后填入
- column_count: 数据列数，文件解析后填入
- column_info: 列信息，以 JSON 格式存储各列的名称、类型等元数据
- status: 数据集状态，默认 "pending"（待处理），可选 "ready"（就绪）、"error"（错误）
- error_message: 错误信息，当处理失败时记录具体的错误描述
- created_at: 数据集创建时间，由数据库服务器自动生成
- updated_at: 数据集最后更新时间，在记录更新时自动刷新
"""

from sqlalchemy import Column, String, ForeignKey, Integer, JSON, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class Dataset(Base):
    """数据集模型类，映射到数据库中的 datasets 表"""

    __tablename__ = "datasets"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 数据集名称：必填字段，用于界面展示
    name = Column(String, nullable=False)
    # 数据集描述：可选字段，用于说明数据集的内容和用途
    description = Column(String)
    # 所属项目外键：关联 projects 表，表示该数据集隶属于哪个项目
    project_id = Column(String, ForeignKey("projects.id"))
    # 文件存储路径：服务器上实际文件的存放位置
    file_path = Column(String)
    # 文件类型：标识上传文件的格式，如 "csv"、"xlsx"、"json" 等
    file_type = Column(String)
    # 文件大小：以字节为单位记录原始文件的大小
    file_size = Column(Integer)
    # 数据行数：文件解析完成后的总行数
    row_count = Column(Integer)
    # 数据列数：文件解析完成后的总列数
    column_count = Column(Integer)
    # 列信息：JSON 格式，存储每列的详细元数据（列名、数据类型、空值数量等）
    column_info = Column(JSON)
    # 数据集状态："pending"（待处理）、"processing"（处理中）、"ready"（就绪）、"error"（错误）
    status = Column(String, default="pending")
    # 错误信息：当状态为 "error" 时，记录具体的错误描述信息
    error_message = Column(String)
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间：每次更新记录时自动刷新为当前时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
