"""
报告模型（Report Model）

定义分析报告的数据结构，每个报告关联一个分析任务，
用于生成和存储分析结果的可视化报告。报告支持多种输出格式。

属性说明：
- id: 报告唯一标识（UUID 字符串），主键
- analysis_id: 关联分析任务的外键，关联 analyses 表的 id 字段
- name: 报告名称
- template_id: 使用的报告模板 ID（可选）
- format: 报告输出格式（如 "pdf"、"html"、"markdown" 等）
- content: 报告内容，以 JSON 格式存储报告的结构化数据和布局信息
- html_content: 生成的 HTML 内容，用于预览
- summary: 报告摘要文本
- charts: 图表数据列表（JSON）
- share_token: 分享令牌（用于生成分享链接）
- share_expires_at: 分享链接过期时间
- status: 报告生成状态，默认 "pending"（待生成），可选 "generating"、"completed"、"failed"
- created_at: 报告创建时间，由数据库服务器自动生成
- completed_at: 报告生成完成时间，生成完毕后填入
"""

from sqlalchemy import Column, String, ForeignKey, JSON, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base
import uuid
import secrets
from datetime import datetime, timedelta


class Report(Base):
    """报告模型类，映射到数据库中的 reports 表"""

    __tablename__ = "reports"  # 数据库表名

    # 主键：使用 UUID v4 自动生成唯一标识
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # 关联分析任务外键：关联 analyses 表，表示该报告基于哪个分析任务生成
    analysis_id = Column(String, ForeignKey("analyses.id"))
    # 报告名称：用于界面展示和下载时的文件名
    name = Column(String)
    # 报告模板 ID：标识使用的模板
    template_id = Column(String, default="default")
    # 报告格式：指定输出格式，如 "pdf"、"html"、"markdown"、"docx" 等
    format = Column(String)
    # 报告内容：JSON 对象，存储报告的结构化数据（标题、章节、图表、表格等）
    content = Column(JSON)
    # HTML 内容：生成的 HTML 格式报告，用于预览
    html_content = Column(Text, nullable=True)
    # 报告摘要：自动生成的摘要文本
    summary = Column(Text, nullable=True)
    # 图表数据：存储图表配置和数据
    charts = Column(JSON, nullable=True)
    # 分享令牌：用于生成公开分享链接
    share_token = Column(String, unique=True, nullable=True)
    # 分享链接过期时间
    share_expires_at = Column(DateTime(timezone=True), nullable=True)
    # 报告状态："pending"（待生成）、"generating"（生成中）、"completed"（已完成）、"failed"（失败）
    status = Column(String, default="pending")
    # 创建时间：插入记录时由数据库服务器自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 完成时间：报告生成完毕后记录的完成时刻
    completed_at = Column(DateTime(timezone=True))

    @staticmethod
    def generate_share_token() -> str:
        """生成安全的分享令牌"""
        return secrets.token_urlsafe(32)

    def set_share_token(self, expires_hours: int = 24):
        """设置分享令牌和过期时间"""
        self.share_token = self.generate_share_token()
        self.share_expires_at = datetime.utcnow() + timedelta(hours=expires_hours)

    def is_share_valid(self) -> bool:
        """检查分享链接是否有效"""
        if not self.share_token or not self.share_expires_at:
            return False
        return datetime.utcnow() < self.share_expires_at
