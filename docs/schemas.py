"""
Pydantic Schemas for Request/Response Validation
Pydantic 请求/响应验证模型定义模块

本模块定义了DataMind平台中所有API请求和响应的数据验证模型（Schema）。
使用Pydantic库进行数据验证、序列化和反序列化。
主要包含以下模块的Schema定义：
- 用户管理（User）：用户注册、登录、信息更新等
- 项目管理（Project）：项目的创建、更新、查询等
- 数据集管理（Dataset）：数据集的上传、信息查询等
- 分析任务（Analysis）：数据分析任务的创建和结果返回
- 报告生成（Report）：报告的配置和生成
- 智能对话（Chat）：AI对话消息的处理
- 通用响应（Response）：分页、成功/错误响应等
"""

from pydantic import BaseModel, EmailStr, Field, Optional
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== 用户相关模型 ====================

class UserBase(BaseModel):
    """
    用户基础模型
    
    定义用户的基本信息字段，作为其他用户相关模型的基类。
    包含用户名和邮箱两个核心字段。
    
    Attributes:
        username: 用户名，长度限制3-50个字符
        email: 邮箱地址，必须符合邮箱格式
    """
    username: str = Field(..., min_length=3, max_length=50, description="用户名，3-50个字符")
    email: EmailStr = Field(..., description="用户邮箱地址")


class UserCreate(UserBase):
    """
    用户创建模型
    
    用于用户注册时的数据验证，继承自UserBase。
    在基础信息上增加了密码和可选的完整姓名字段。
    
    Attributes:
        username: 用户名（继承自UserBase）
        email: 邮箱地址（继承自UserBase）
        password: 登录密码，至少6个字符
        full_name: 可选的完整姓名
    """
    password: str = Field(..., min_length=6, description="登录密码，至少6个字符")
    full_name: Optional[str] = Field(None, description="用户完整姓名")


class UserUpdate(BaseModel):
    """
    用户信息更新模型
    
    用于用户修改个人资料时的数据验证。
    所有字段均为可选，用户可以选择性地更新部分信息。
    
    Attributes:
        full_name: 可选的完整姓名
        avatar_url: 可选的头像图片URL
    """
    full_name: Optional[str] = Field(None, description="用户完整姓名")
    avatar_url: Optional[str] = Field(None, description="头像图片URL地址")


class UserResponse(UserBase):
    """
    用户响应模型
    
    用于API返回用户信息时的数据序列化。
    包含用户的完整信息，但不包含敏感信息如密码。
    
    Attributes:
        id: 用户唯一标识符
        username: 用户名（继承自UserBase）
        email: 邮箱地址（继承自UserBase）
        full_name: 完整姓名
        avatar_url: 头像URL
        role: 用户角色（如：admin, user等）
        is_active: 账户是否激活
        created_at: 账户创建时间
    
    Config:
        from_attributes: 允许从ORM模型属性直接创建实例
    """
    id: str = Field(..., description="用户唯一标识符")
    full_name: Optional[str] = Field(None, description="用户完整姓名")
    avatar_url: Optional[str] = Field(None, description="头像图片URL")
    role: str = Field(..., description="用户角色")
    is_active: bool = Field(..., description="账户是否处于激活状态")
    created_at: datetime = Field(..., description="账户创建时间")

    class Config:
        # 允许从ORM模型的属性直接创建Pydantic模型实例
        from_attributes = True


class TokenResponse(BaseModel):
    """
    令牌响应模型
    
    用户登录成功后返回的认证令牌信息。
    包含访问令牌和刷新令牌，用于后续的API认证。
    
    Attributes:
        access_token: JWT访问令牌，用于API请求认证
        refresh_token: JWT刷新令牌，用于获取新的访问令牌
        token_type: 令牌类型，默认为"bearer"
    """
    access_token: str = Field(..., description="JWT访问令牌")
    refresh_token: str = Field(..., description="JWT刷新令牌")
    token_type: str = Field(default="bearer", description="令牌类型")


class LoginRequest(BaseModel):
    """
    登录请求模型
    
    用户登录时提交的数据验证模型。
    
    Attributes:
        username: 用户名
        password: 登录密码
    """
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="登录密码")


# ==================== 项目相关模型 ====================

class ProjectBase(BaseModel):
    """
    项目基础模型
    
    定义项目的基本信息字段，作为其他项目相关模型的基类。
    
    Attributes:
        name: 项目名称，1-200个字符
        description: 项目描述，可选
        visibility: 项目可见性，默认为"private"（私有）
        tags: 项目标签列表，默认为空列表
        settings: 项目设置字典，默认为空字典
    """
    name: str = Field(..., min_length=1, max_length=200, description="项目名称，1-200个字符")
    description: Optional[str] = Field(None, description="项目描述")
    visibility: str = Field(default="private", description="项目可见性：private-私有，public-公开")
    tags: List[str] = Field(default=[], description="项目标签列表")
    settings: Dict[str, Any] = Field(default={}, description="项目设置配置")


class ProjectCreate(ProjectBase):
    """
    项目创建模型
    
    用于创建新项目时的数据验证，继承自ProjectBase。
    当前没有额外字段，直接使用父类的所有字段。
    """
    pass


class ProjectUpdate(BaseModel):
    """
    项目信息更新模型
    
    用于更新项目信息时的数据验证。
    所有字段均为可选，允许部分更新。
    
    Attributes:
        name: 可选的项目名称
        description: 可选的项目描述
        visibility: 可选的项目可见性
        tags: 可选的项目标签列表
        settings: 可选的项目设置
    """
    name: Optional[str] = Field(None, description="项目名称")
    description: Optional[str] = Field(None, description="项目描述")
    visibility: Optional[str] = Field(None, description="项目可见性")
    tags: Optional[List[str]] = Field(None, description="项目标签列表")
    settings: Optional[Dict[str, Any]] = Field(None, description="项目设置配置")


class ProjectResponse(ProjectBase):
    """
    项目响应模型
    
    用于API返回项目信息时的数据序列化。
    
    Attributes:
        id: 项目唯一标识符
        user_id: 项目所属用户ID
        created_at: 项目创建时间
        updated_at: 项目最后更新时间
        name: 项目名称（继承自ProjectBase）
        description: 项目描述（继承自ProjectBase）
        visibility: 项目可见性（继承自ProjectBase）
        tags: 项目标签（继承自ProjectBase）
        settings: 项目设置（继承自ProjectBase）
    
    Config:
        from_attributes: 允许从ORM模型属性直接创建实例
    """
    id: str = Field(..., description="项目唯一标识符")
    user_id: str = Field(..., description="项目所属用户ID")
    created_at: datetime = Field(..., description="项目创建时间")
    updated_at: datetime = Field(..., description="项目最后更新时间")

    class Config:
        from_attributes = True


# ==================== 数据集相关模型 ====================

class DatasetBase(BaseModel):
    """
    数据集基础模型
    
    定义数据集的基本信息字段。
    
    Attributes:
        name: 数据集名称，1-200个字符
        description: 数据集描述，可选
    """
    name: str = Field(..., min_length=1, max_length=200, description="数据集名称，1-200个字符")
    description: Optional[str] = Field(None, description="数据集描述")


class DatasetCreate(DatasetBase):
    """
    数据集创建模型
    
    用于创建新数据集时的数据验证。
    
    Attributes:
        name: 数据集名称（继承自DatasetBase）
        description: 数据集描述（继承自DatasetBase）
        project_id: 所属项目ID
    """
    project_id: str = Field(..., description="所属项目ID")


class ColumnInfo(BaseModel):
    """
    数据列信息模型
    
    描述数据集中某一列的元数据信息。
    
    Attributes:
        name: 列名
        type: 数据类型（如：integer, float, string, datetime等）
        nullable: 是否允许为空值
        sample: 样本数据值，可选
    """
    name: str = Field(..., description="列名")
    type: str = Field(..., description="数据类型")
    nullable: bool = Field(..., description="是否允许为空")
    sample: Optional[Any] = Field(None, description="样本数据值")


class DatasetResponse(DatasetBase):
    """
    数据集响应模型
    
    用于API返回数据集详细信息时的数据序列化。
    包含数据集的完整元数据和预览信息。
    
    Attributes:
        id: 数据集唯一标识符
        project_id: 所属项目ID
        file_path: 数据文件存储路径
        file_type: 文件类型（如：csv, xlsx, json等）
        file_size: 文件大小（字节）
        row_count: 数据行数
        column_count: 数据列数
        column_info: 列信息列表
        preview_data: 预览数据（前N行）
        status: 数据集状态（如：processing, ready, error等）
        error_message: 错误信息（如果处理失败）
        created_at: 创建时间
        name: 数据集名称（继承自DatasetBase）
        description: 数据集描述（继承自DatasetBase）
    
    Config:
        from_attributes: 允许从ORM模型属性直接创建实例
    """
    id: str = Field(..., description="数据集唯一标识符")
    project_id: str = Field(..., description="所属项目ID")
    file_path: str = Field(..., description="数据文件存储路径")
    file_type: str = Field(..., description="文件类型（csv/xlsx/json等）")
    file_size: Optional[int] = Field(None, description="文件大小（字节）")
    row_count: Optional[int] = Field(None, description="数据行数")
    column_count: Optional[int] = Field(None, description="数据列数")
    column_info: Optional[List[ColumnInfo]] = Field(None, description="列元数据信息列表")
    preview_data: Optional[List[Dict]] = Field(None, description="预览数据（前N行）")
    status: str = Field(..., description="数据集状态：processing-处理中, ready-就绪, error-错误")
    error_message: Optional[str] = Field(None, description="错误信息（如果有）")
    created_at: datetime = Field(..., description="创建时间")

    class Config:
        from_attributes = True


# ==================== 分析任务相关模型 ====================

class AnalysisBase(BaseModel):
    """
    分析任务基础模型
    
    定义数据分析任务的基本配置字段。
    
    Attributes:
        name: 分析任务名称，可选
        analysis_type: 分析类型，支持：trend(趋势), comparison(对比), 
                      distribution(分布), correlation(相关性), 
                      regression(回归), clustering(聚类)
        config: 分析配置参数字典
    """
    name: Optional[str] = Field(None, description="分析任务名称")
    analysis_type: str = Field(
        ..., 
        description="分析类型：trend|comparison|distribution|correlation|regression|clustering"
    )
    config: Dict[str, Any] = Field(default={}, description="分析配置参数")


class AnalysisCreate(AnalysisBase):
    """
    分析任务创建模型
    
    用于创建新的数据分析任务。
    
    Attributes:
        name: 分析任务名称（继承自AnalysisBase）
        analysis_type: 分析类型（继承自AnalysisBase）
        config: 分析配置（继承自AnalysisBase）
        project_id: 所属项目ID
        dataset_id: 可选的目标数据集ID
    """
    project_id: str = Field(..., description="所属项目ID")
    dataset_id: Optional[str] = Field(None, description="目标数据集ID")


class AnalysisResponse(AnalysisBase):
    """
    分析任务响应模型
    
    用于API返回分析任务的详细信息和结果。
    
    Attributes:
        id: 分析任务唯一标识符
        project_id: 所属项目ID
        dataset_id: 目标数据集ID
        result: 分析结果数据
        summary: 分析结果摘要/描述
        status: 任务状态（如：pending, running, completed, failed等）
        progress: 任务进度百分比（0-100）
        error_message: 错误信息（如果执行失败）
        execution_time: 执行耗时（秒）
        created_at: 创建时间
        completed_at: 完成时间
        name: 任务名称（继承自AnalysisBase）
        analysis_type: 分析类型（继承自AnalysisBase）
        config: 分析配置（继承自AnalysisBase）
    
    Config:
        from_attributes: 允许从ORM模型属性直接创建实例
    """
    id: str = Field(..., description="分析任务唯一标识符")
    project_id: str = Field(..., description="所属项目ID")
    dataset_id: Optional[str] = Field(None, description="目标数据集ID")
    result: Optional[Dict] = Field(None, description="分析结果数据")
    summary: Optional[str] = Field(None, description="分析结果摘要")
    status: str = Field(..., description="任务状态：pending-待处理, running-运行中, completed-完成, failed-失败")
    progress: int = Field(..., description="任务进度百分比（0-100）")
    error_message: Optional[str] = Field(None, description="错误信息（如果有）")
    execution_time: Optional[float] = Field(None, description="执行耗时（秒）")
    created_at: datetime = Field(..., description="创建时间")
    completed_at: Optional[datetime] = Field(None, description="完成时间")

    class Config:
        from_attributes = True


# ==================== 报告相关模型 ====================

class ReportBase(BaseModel):
    """
    报告基础模型
    
    定义报告的基本配置字段。
    
    Attributes:
        title: 报告标题，1-300个字符
        template: 报告模板名称，默认为"standard"
        format: 报告格式，默认为"docx"（Word文档）
    """
    title: str = Field(..., min_length=1, max_length=300, description="报告标题，1-300个字符")
    template: Optional[str] = Field(default="standard", description="报告模板名称")
    format: str = Field(default="docx", description="报告格式：docx/pdf等")


class ReportCreate(ReportBase):
    """
    报告创建模型
    
    用于创建新报告时的数据验证。
    
    Attributes:
        title: 报告标题（继承自ReportBase）
        template: 报告模板（继承自ReportBase）
        format: 报告格式（继承自ReportBase）
        project_id: 所属项目ID
        analysis_id: 关联的分析任务ID，可选
        content: 报告内容配置
    """
    project_id: str = Field(..., description="所属项目ID")
    analysis_id: Optional[str] = Field(None, description="关联的分析任务ID")
    content: Optional[Dict] = Field(None, description="报告内容配置")


class ReportResponse(ReportBase):
    """
    报告响应模型
    
    用于API返回报告信息时的数据序列化。
    
    Attributes:
        id: 报告唯一标识符
        project_id: 所属项目ID
        analysis_id: 关联的分析任务ID
        content: 报告内容
        file_path: 生成的报告文件路径
        created_at: 创建时间
        updated_at: 最后更新时间
        title: 报告标题（继承自ReportBase）
        template: 报告模板（继承自ReportBase）
        format: 报告格式（继承自ReportBase）
    
    Config:
        from_attributes: 允许从ORM模型属性直接创建实例
    """
    id: str = Field(..., description="报告唯一标识符")
    project_id: str = Field(..., description="所属项目ID")
    analysis_id: Optional[str] = Field(None, description="关联的分析任务ID")
    content: Optional[Dict] = Field(None, description="报告内容")
    file_path: Optional[str] = Field(None, description="生成的报告文件路径")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="最后更新时间")

    class Config:
        from_attributes = True


# ==================== 智能对话相关模型 ====================

class ChatMessageBase(BaseModel):
    """
    聊天消息基础模型
    
    定义聊天消息的基本字段。
    
    Attributes:
        content: 消息内容文本
    """
    content: str = Field(..., description="消息内容")


class ChatMessageCreate(ChatMessageBase):
    """
    聊天消息创建模型
    
    用于发送新消息时的数据验证。
    
    Attributes:
        content: 消息内容（继承自ChatMessageBase）
        conversation_id: 对话会话ID，可选（新对话可不传）
        project_id: 关联的项目ID，可选
        dataset_ids: 关联的数据集ID列表
        context: 额外的上下文信息
    """
    conversation_id: Optional[str] = Field(None, description="对话会话ID")
    project_id: Optional[str] = Field(None, description="关联的项目ID")
    dataset_ids: List[str] = Field(default=[], description="关联的数据集ID列表")
    context: Dict[str, Any] = Field(default={}, description="额外的上下文信息")


class ChatMessageResponse(BaseModel):
    """
    聊天消息响应模型
    
    用于API返回AI助手的回复消息。
    
    Attributes:
        conversation_id: 对话会话ID
        message_id: 消息唯一标识符
        content: AI回复的消息内容
        actions: 建议的操作列表
        data_references: 引用的数据参考
    """
    conversation_id: str = Field(..., description="对话会话ID")
    message_id: str = Field(..., description="消息唯一标识符")
    content: str = Field(..., description="AI回复的消息内容")
    actions: Optional[List[Dict]] = Field(default=[], description="建议的操作列表")
    data_references: Optional[List[Dict]] = Field(default=[], description="引用的数据参考")


class ConversationResponse(BaseModel):
    """
    对话会话响应模型
    
    用于API返回对话会话信息。
    
    Attributes:
        id: 会话唯一标识符
        project_id: 关联的项目ID
        user_id: 所属用户ID
        title: 会话标题
        created_at: 创建时间
        updated_at: 最后更新时间
    
    Config:
        from_attributes: 允许从ORM模型属性直接创建实例
    """
    id: str = Field(..., description="会话唯一标识符")
    project_id: Optional[str] = Field(None, description="关联的项目ID")
    user_id: str = Field(..., description="所属用户ID")
    title: Optional[str] = Field(None, description="会话标题")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="最后更新时间")

    class Config:
        from_attributes = True


# ==================== 图表配置模型 ====================

class ChartConfig(BaseModel):
    """
    图表配置模型
    
    定义数据可视化图表的配置参数。
    支持多种图表类型和自定义选项。
    
    Attributes:
        chart_type: 图表类型，支持：bar(柱状图), line(折线图), pie(饼图),
                   scatter(散点图), radar(雷达图), gauge(仪表盘),
                   funnel(漏斗图), treemap(树图)等
        x_axis: X轴字段名
        y_axis: Y轴字段名
        series: 数据系列配置列表
        options: 额外的图表选项
    """
    chart_type: str = Field(
        ..., 
        description="图表类型：bar|line|pie|scatter|radar|gauge|funnel|treemap"
    )
    x_axis: Optional[str] = Field(None, description="X轴字段名")
    y_axis: Optional[str] = Field(None, description="Y轴字段名")
    series: List[Dict[str, Any]] = Field(default=[], description="数据系列配置列表")
    options: Dict[str, Any] = Field(default={}, description="额外的图表选项")


# ==================== 通用响应模型 ====================

class PaginatedResponse(BaseModel):
    """
    分页响应模型
    
    用于返回分页数据的统一格式。
    
    Attributes:
        items: 当前页的数据项列表
        total: 总数据项数量
        page: 当前页码（从1开始）
        page_size: 每页数据项数量
        pages: 总页数
    """
    items: List[Any] = Field(..., description="当前页的数据项列表")
    total: int = Field(..., description="总数据项数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数据项数量")
    pages: int = Field(..., description="总页数")


class SuccessResponse(BaseModel):
    """
    成功响应模型
    
    用于API操作成功时的统一响应格式。
    
    Attributes:
        success: 是否成功，固定为True
        message: 成功提示消息，默认为"操作成功"
        data: 可选的响应数据
    """
    success: bool = Field(default=True, description="操作是否成功")
    message: str = Field(default="操作成功", description="成功提示消息")
    data: Optional[Any] = Field(None, description="响应数据")


class ErrorResponse(BaseModel):
    """
    错误响应模型
    
    用于API操作失败时的统一响应格式。
    
    Attributes:
        success: 是否成功，固定为False
        error: 错误详情字典，包含错误码和错误信息
    """
    success: bool = Field(default=False, description="操作是否成功")
    error: Dict[str, str] = Field(..., description="错误详情：包含code和message")
