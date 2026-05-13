"""
数据库模型模块

本模块定义了DataMind平台的所有数据库模型，使用SQLAlchemy ORM进行数据库操作。
包含以下核心模型：
    - User: 用户模型，管理系统用户信息
    - Project: 项目模型，管理数据分析项目
    - Dataset: 数据集模型，管理上传的数据文件
    - Analysis: 分析任务模型，管理数据分析任务
    - Report: 报告模型，管理生成的分析报告
    - ChatConversation: 对话模型，管理AI聊天会话
    - ChatMessage: 消息模型，管理对话中的消息记录

所有模型都继承自SQLAlchemy的Base类，使用UUID作为主键，支持JSON字段存储灵活数据。
"""

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, Float, BigInteger, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid


class User(Base):
    """
    用户模型
    
    存储平台用户的基本信息，包括登录凭证、个人资料和权限信息。
    一个用户可以创建多个项目、参与多个对话。
    
    属性:
        id: 用户唯一标识符(UUID)
        username: 用户名，用于登录和显示
        email: 邮箱地址，用于登录和通知
        password_hash: 密码哈希值，不存储明文密码
        full_name: 用户全名
        avatar_url: 头像图片URL
        role: 用户角色(user/admin)
        is_active: 账户是否激活
        created_at: 账户创建时间
        updated_at: 最后更新时间
    """
    __tablename__ = "users"

    # 主键字段，使用UUID作为唯一标识符
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 用户名，唯一且不能为空，建立索引提高查询效率
    username = Column(String(50), unique=True, nullable=False, index=True)
    # 邮箱地址，唯一且不能为空，建立索引
    email = Column(String(255), unique=True, nullable=False, index=True)
    # 密码哈希，存储加密后的密码，不存储明文
    password_hash = Column(String(255), nullable=False)
    # 用户全名，可选字段
    full_name = Column(String(100))
    # 头像URL，可选字段
    avatar_url = Column(String(500))
    # 用户角色，默认为普通用户(user)，可选admin
    role = Column(String(20), default="user")
    # 账户状态，默认为激活状态
    is_active = Column(Boolean, default=True)
    # 创建时间，使用数据库服务器时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间，记录最后一次修改时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系定义：一个用户可以有多个项目，级联删除用户时同时删除其所有项目
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")
    # 关系定义：一个用户可以参与多个对话
    conversations = relationship("ChatConversation", back_populates="user", cascade="all, delete-orphan")


class Project(Base):
    """
    项目模型
    
    数据分析项目的核心容器，用于组织相关的数据集、分析任务和报告。
    每个项目属于一个用户，可以包含多个数据集、分析任务和报告。
    
    属性:
        id: 项目唯一标识符(UUID)
        name: 项目名称
        description: 项目描述
        user_id: 所属用户ID，外键关联users表
        visibility: 可见性(private/public)
        tags: 项目标签列表，JSON格式存储
        settings: 项目设置，JSON格式存储
        created_at: 项目创建时间
        updated_at: 最后更新时间
    """
    __tablename__ = "projects"

    # 主键字段，使用UUID
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 项目名称，必填
    name = Column(String(200), nullable=False)
    # 项目描述，长文本类型
    description = Column(Text)
    # 外键：关联到用户表，级联删除
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # 可见性设置，默认为私有
    visibility = Column(String(20), default="private")
    # 标签列表，使用JSON格式存储数组
    tags = Column(JSON, default=list)
    # 项目设置，使用JSON格式存储字典
    settings = Column(JSON, default=dict)
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系定义：多对一，项目属于一个用户
    user = relationship("User", back_populates="projects")
    # 关系定义：一对多，项目包含多个数据集
    datasets = relationship("Dataset", back_populates="project", cascade="all, delete-orphan")
    # 关系定义：一对多，项目包含多个分析任务
    analyses = relationship("Analysis", back_populates="project", cascade="all, delete-orphan")
    # 关系定义：一对多，项目包含多个报告
    reports = relationship("Report", back_populates="project", cascade="all, delete-orphan")
    # 关系定义：一对多，项目包含多个对话
    conversations = relationship("ChatConversation", back_populates="project", cascade="all, delete-orphan")


class Dataset(Base):
    """
    数据集模型
    
    存储用户上传的数据文件信息，包括文件元数据、数据预览和统计信息。
    支持CSV、Excel等多种格式，记录数据的行列数、列信息等。
    
    属性:
        id: 数据集唯一标识符(UUID)
        name: 数据集名称
        description: 数据集描述
        project_id: 所属项目ID，外键关联projects表
        file_path: 文件存储路径
        file_type: 文件类型(csv/xlsx等)
        file_size: 文件大小(字节)
        row_count: 数据行数
        column_count: 数据列数
        column_info: 列信息(列名、类型等)，JSON格式
        preview_data: 数据预览(前N行)，JSON格式
        data_hash: 数据文件哈希值，用于去重和完整性校验
        status: 处理状态(pending/processing/completed/error)
        error_message: 错误信息，处理失败时记录
        created_at: 上传时间
        updated_at: 最后更新时间
    """
    __tablename__ = "datasets"

    # 主键字段
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 数据集名称
    name = Column(String(200), nullable=False)
    # 数据集描述
    description = Column(Text)
    # 外键：关联到项目表，级联删除
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    # 文件在服务器上的存储路径
    file_path = Column(String(500), nullable=False)
    # 文件类型标识
    file_type = Column(String(20), nullable=False)
    # 文件大小，使用BigInteger支持大文件
    file_size = Column(BigInteger)
    # 数据行数
    row_count = Column(Integer)
    # 数据列数
    column_count = Column(Integer)
    # 列信息，包含列名、数据类型、统计信息等
    column_info = Column(JSON)
    # 预览数据，存储前N行数据用于快速展示
    preview_data = Column(JSON)
    # 数据哈希值，用于检测重复上传和数据完整性
    data_hash = Column(String(64))
    # 处理状态：pending(待处理)、processing(处理中)、completed(完成)、error(错误)
    status = Column(String(20), default="pending")
    # 错误信息，当status为error时记录详细错误
    error_message = Column(Text)
    # 上传时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系定义：多对一，数据集属于一个项目
    project = relationship("Project", back_populates="datasets")


class Analysis(Base):
    """
    分析任务模型
    
    记录数据分析任务的执行信息，包括分析类型、配置参数、执行结果和状态。
    支持统计分析、机器学习等多种分析类型，可追踪执行进度和耗时。
    
    属性:
        id: 分析任务唯一标识符(UUID)
        name: 分析任务名称
        project_id: 所属项目ID，外键关联projects表
        dataset_id: 关联数据集ID，外键关联datasets表
        analysis_type: 分析类型(statistical/ml等)
        config: 分析配置参数，JSON格式
        result: 分析结果数据，JSON格式
        summary: 分析结果摘要
        status: 执行状态(pending/running/completed/error)
        progress: 执行进度(0-100)
        error_message: 错误信息
        execution_time: 执行耗时(秒)
        created_at: 创建时间
        completed_at: 完成时间
    """
    __tablename__ = "analyses"

    # 主键字段
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 分析任务名称
    name = Column(String(200))
    # 外键：关联到项目表，级联删除
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    # 外键：关联到数据集表，数据集删除时设为NULL
    dataset_id = Column(String(36), ForeignKey("datasets.id", ondelete="SET NULL"))
    # 分析类型，如statistical、ml、visualization等
    analysis_type = Column(String(50), nullable=False)
    # 分析配置，包含算法参数、筛选条件等
    config = Column(JSON, default=dict)
    # 分析结果，存储完整的分析输出
    result = Column(JSON)
    # 结果摘要，文本形式的总结
    summary = Column(Text)
    # 执行状态
    status = Column(String(20), default="pending")
    # 执行进度，0-100的整数
    progress = Column(Integer, default=0)
    # 错误信息
    error_message = Column(Text)
    # 执行耗时，单位为秒
    execution_time = Column(Float)
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 完成时间，任务结束时设置
    completed_at = Column(DateTime(timezone=True))

    # 关系定义：多对一，分析任务属于一个项目
    project = relationship("Project", back_populates="analyses")
    # 关系定义：多对一，分析任务关联一个数据集
    dataset = relationship("Dataset")


class Report(Base):
    """
    报告模型
    
    存储生成的分析报告信息，支持多种格式(DOCX、PDF等)和模板。
    报告基于分析任务结果生成，可下载和分享。
    
    属性:
        id: 报告唯一标识符(UUID)
        title: 报告标题
        project_id: 所属项目ID，外键关联projects表
        analysis_id: 关联分析任务ID，外键关联analyses表
        content: 报告内容数据，JSON格式
        file_path: 报告文件存储路径
        format: 报告格式(docx/pdf等)
        template: 使用的模板名称
        created_at: 创建时间
        updated_at: 最后更新时间
    """
    __tablename__ = "reports"

    # 主键字段
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 报告标题
    title = Column(String(300), nullable=False)
    # 外键：关联到项目表，级联删除
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    # 外键：关联到分析任务表，分析任务删除时设为NULL
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="SET NULL"))
    # 报告内容，JSON格式存储结构化内容
    content = Column(JSON)
    # 生成的报告文件路径
    file_path = Column(String(500))
    # 报告格式，默认为docx
    format = Column(String(20), default="docx")
    # 使用的模板名称
    template = Column(String(50))
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系定义：多对一，报告属于一个项目
    project = relationship("Project", back_populates="reports")
    # 关系定义：多对一，报告基于一个分析任务生成
    analysis = relationship("Analysis")


class ChatConversation(Base):
    """
    对话模型
    
    管理用户与AI助手的聊天会话，支持项目上下文关联。
    每个对话包含多条消息，可存储上下文信息用于多轮对话。
    
    属性:
        id: 对话唯一标识符(UUID)
        project_id: 关联项目ID，可选，外键关联projects表
        user_id: 所属用户ID，外键关联users表
        title: 对话标题
        context: 对话上下文信息，JSON格式
        created_at: 创建时间
        updated_at: 最后更新时间
    """
    __tablename__ = "chat_conversations"

    # 主键字段
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 外键：关联到项目表，可选关联，级联删除
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"))
    # 外键：关联到用户表，必填
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # 对话标题，可根据第一条消息自动生成
    title = Column(String(200))
    # 上下文信息，存储对话状态、引用数据等
    context = Column(JSON, default=dict)
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # 更新时间
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系定义：多对一，对话可关联一个项目
    project = relationship("Project", back_populates="conversations")
    # 关系定义：多对一，对话属于一个用户
    user = relationship("User", back_populates="conversations")
    # 关系定义：一对多，对话包含多条消息
    messages = relationship("ChatMessage", back_populates="conversation", cascade="all, delete-orphan")


class ChatMessage(Base):
    """
    消息模型
    
    存储对话中的单条消息，支持用户消息和AI回复。
    可附加元数据存储额外信息如引用数据源、执行命令等。
    
    属性:
        id: 消息唯一标识符(UUID)
        conversation_id: 所属对话ID，外键关联chat_conversations表
        role: 消息角色(user/assistant/system)
        content: 消息内容
        metadata: 消息元数据，JSON格式
        created_at: 创建时间
    """
    __tablename__ = "chat_messages"

    # 主键字段
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    # 外键：关联到对话表，级联删除
    conversation_id = Column(String(36), ForeignKey("chat_conversations.id", ondelete="CASCADE"), nullable=False)
    # 消息角色：user(用户)、assistant(AI助手)、system(系统)
    role = Column(String(20), nullable=False)
    # 消息内容，长文本类型
    content = Column(Text, nullable=False)
    # 元数据，存储额外信息如引用数据、命令执行结果等
    metadata = Column(JSON)
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系定义：多对一，消息属于一个对话
    conversation = relationship("ChatConversation", back_populates="messages")
