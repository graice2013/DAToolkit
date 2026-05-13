"""
分析任务模型（Analysis Model）

定义数据分析任务的数据结构，每个分析任务归属于一个项目，
并关联一个数据集作为分析对象。记录分析的类型、配置、结果和执行状态。

属性说明：
- id: 分析任务唯一标识（UUID 字符串），主键
- name: 分析任务名称，不可为空
- project_id: 所属项目的外键，关联 projects 表的 id 字段
- dataset_id: 关联数据集的外键，关联 datasets 表的 id 字段
- analysis_type: 分析类型（如 "descriptive"、"correlation"、"regression" 等），不可为空
- config: 分析配置，以 JSON 格式存储分析参数和选项
- result: 分析结果，以 JSON 格式存储分析输出的数据和图表配置
- summary: 分析摘要，文本格式的分析结论摘要
- status: 任务状态，默认 "pending"（待执行），可选 "running"、"completed"、"failed"
- progress: 执行进度（0-100），默认为 0
- execution_time: 执行耗时（秒），任务完成后记录
- error_message: 错误信息，当任务失败时记录具体的错误描述
- created_at: 任务创建时间，由数据库服务器自动生成
- completed_at: 任务完成时间，任务执行完毕后填入
"""

from sqlalchemy import Column, String, ForeignKey, JSON, Integer, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class Analysis(Base):
    """分析任务模型类，映射到数据库中的 analyses 表"""

    __tablename__ = "analyses"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 分析任务名称：必填字段，用于界面展示
    name = Column(String, nullable=False)
    # 所属项目外键：关联 projects 表，表示该分析任务隶属于哪个项目
    project_id = Column(String, ForeignKey("projects.id"))
    # 关联数据集外键：关联 datasets 表，指定本次分析所使用的数据集
    dataset_id = Column(String, ForeignKey("datasets.id"))
    # 分析类型：标识具体的分析类别，如 "descriptive"（描述性统计）、
    # "correlation"（相关性分析）、"regression"（回归分析）等
    analysis_type = Column(String, nullable=False)
    # 分析配置：JSON 对象，存储分析所需的参数（如选择的列、分析方法选项等）
    config = Column(JSON)
    # 分析结果：JSON 对象，存储分析输出的数据、统计量和图表配置
    result = Column(JSON)
    # 分析摘要：文本格式，由 AI 或系统自动生成的分析结论总结
    summary = Column(String)
    # 任务状态："pending"（待执行）、"running"（执行中）、"completed"（已完成）、"failed"（失败）
    status = Column(String, default="pending")
    # 执行进度：0 到 100 的整数值，表示任务完成的百分比
    progress = Column(Integer, default=0)
    # 执行耗时：以秒为单位的浮点数，记录任务从开始到完成的总耗时
    execution_time = Column(Float)
    # 错误信息：当状态为 "failed" 时，记录具体的错误描述信息
    error_message = Column(String)
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 完成时间：任务执行完毕后记录的完成时刻
    completed_at = Column(DateTime(timezone=True))
