"""
报告数据模式（Report Schemas）
==============================

本模块定义了报告生成相关的 Pydantic 数据模型，用于报告导出请求的参数验证
以及报告生成结果的响应序列化。

包含的模型：
- ReportRequest: 报告生成/导出时的请求模型
- ReportResponse: 报告生成结果的响应模型
- ReportTemplate: 报告模板模型
- ReportTemplateResponse: 模板列表响应模型
- ShareReportRequest: 分享报告请求模型
- ShareReportResponse: 分享报告响应模型
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Dict, Any


class ReportRequest(BaseModel):
    """
    报告请求模型

    用于请求生成或导出分析报告时的参数验证。

    Attributes:
        analysis_id: 关联的分析任务 ID，必填，指定要生成报告的分析结果
        format: 报告导出格式，默认为 "html"，支持 csv、xlsx、pdf、html 等格式
        template_id: 报告模板 ID，可选，默认使用 default 模板
        include_charts: 是否包含图表，默认 True
        include_summary: 是否包含摘要，默认 True
    """

    analysis_id: str  # 关联的分析任务 ID
    format: str = "html"  # 导出格式，默认 HTML
    template_id: str = "default"  # 模板 ID
    include_charts: bool = True  # 是否包含图表
    include_summary: bool = True  # 是否包含摘要


class ReportResponse(BaseModel):
    """
    报告响应模型

    用于 API 返回报告生成结果时的数据序列化。
    包含操作状态、提示消息和实际数据。

    Attributes:
        success: 操作是否成功，默认为 True
        message: 提示消息（如错误信息或成功提示），可选
        data: 报告的实际数据内容，可选
    """

    success: bool = True  # 操作是否成功
    message: Optional[str] = None  # 提示消息
    data: Optional[Dict] = None  # 报告数据


class ReportDetailResponse(BaseModel):
    """
    报告详情响应模型

    用于返回完整的报告信息。

    Attributes:
        id: 报告 ID
        analysis_id: 关联的分析任务 ID
        name: 报告名称
        template_id: 模板 ID
        format: 报告格式
        content: 报告内容（JSON）
        html_content: HTML 内容
        summary: 报告摘要
        charts: 图表数据
        share_token: 分享令牌
        share_expires_at: 分享过期时间
        status: 报告状态
        created_at: 创建时间
        completed_at: 完成时间
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    analysis_id: str
    name: str
    template_id: Optional[str] = "default"
    format: str
    content: Optional[Dict] = None
    html_content: Optional[str] = None
    summary: Optional[str] = None
    charts: Optional[List] = None
    share_token: Optional[str] = None
    share_expires_at: Optional[datetime] = None
    status: str
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class ReportTemplate(BaseModel):
    """
    报告模板模型

    定义报告模板的结构。

    Attributes:
        id: 模板 ID
        name: 模板名称
        description: 模板描述
        category: 模板分类
        sections: 模板包含的章节列表
        styles: 样式配置
        is_default: 是否为默认模板
    """

    id: str
    name: str
    description: str
    category: str = "general"
    sections: List[str] = ["header", "summary", "data", "charts", "conclusion"]
    styles: Dict[str, Any] = {}
    is_default: bool = False


class ReportTemplateListResponse(BaseModel):
    """模板列表响应模型"""

    templates: List[ReportTemplate]
    total: int


class ShareReportRequest(BaseModel):
    """
    分享报告请求模型

    Attributes:
        expires_hours: 分享链接有效期（小时），默认 24
    """

    expires_hours: int = 24


class ShareReportResponse(BaseModel):
    """
    分享报告响应模型

    Attributes:
        share_url: 分享链接
        share_token: 分享令牌
        expires_at: 过期时间
    """

    share_url: str
    share_token: str
    expires_at: datetime


class ChartData(BaseModel):
    """
    图表数据模型

    Attributes:
        chart_type: 图表类型（bar, line, pie, scatter, radar）
        title: 图表标题
        data: 图表数据
        options: 图表配置选项
    """

    chart_type: str
    title: str
    data: Dict[str, Any]
    options: Optional[Dict[str, Any]] = None


class ReportSection(BaseModel):
    """
    报告章节模型

    Attributes:
        id: 章节 ID
        title: 章节标题
        content: 章节内容
        order: 排序顺序
        section_type: 章节类型（text, table, chart, image）
    """

    id: str
    title: str
    content: Any
    order: int
    section_type: str = "text"
