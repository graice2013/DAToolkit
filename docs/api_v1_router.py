"""
API v1 路由模块

本模块定义了 DataMind 平台的所有 API v1 版本路由端点。
包括用户认证、项目管理、数据集管理、分析任务、报告生成和 AI 聊天等功能。

主要功能模块：
- 用户认证：注册、登录、获取当前用户信息
- 项目管理：创建项目、列出用户项目
- 数据集管理：上传数据集、获取数据集详情
- 分析任务：创建分析任务、执行数据分析
- 报告生成：创建报告
- AI 聊天：智能对话、意图识别
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
import pandas as pd
import numpy as np

# 数据库依赖
from app.database import get_db
# 数据模型/模式定义
from app.schemas import (
    SuccessResponse, TokenResponse, LoginRequest, UserCreate, UserResponse,
    ProjectCreate, ProjectUpdate, ProjectResponse,
    DatasetCreate, DatasetResponse, ColumnInfo,
    AnalysisCreate, AnalysisResponse,
    ReportCreate, ReportResponse,
    ChatMessageCreate, ChatMessageResponse, ConversationResponse
)
# 安全相关功能：密码验证、Token 生成
from app.core.security import (
    verify_password, get_password_hash, create_access_token, create_refresh_token, verify_token
)
# ORM 模型
from app.models import User, Project, Dataset, Analysis, Report, ChatConversation, ChatMessage
# 分析服务
from app.services.analysis_service import StatisticsAnalyzer
# 聊天服务
from app.services.chat_service import IntentClassifier, ConversationManager, ResponseGenerator

# 创建 API 路由器实例
router = APIRouter()


@router.get("/")
async def root():
    """
    根端点 - API 入口
    
    Returns:
        dict: 包含 API 名称和版本信息的字典
    """
    return {"message": "DataMind API v1", "version": "1.0.0"}


@router.post("/auth/register", response_model=SuccessResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册端点
    
    功能：注册新用户，检查用户名和邮箱是否已存在，对密码进行哈希处理后保存。
    
    Args:
        user_data (UserCreate): 用户注册信息，包含用户名、邮箱、密码等
        db (Session): 数据库会话，通过依赖注入获取
    
    Returns:
        SuccessResponse: 注册成功响应，包含新用户ID
    
    Raises:
        HTTPException: 400 - 用户名或邮箱已存在
    """
    # 检查用户名或邮箱是否已存在
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")

    # 对密码进行哈希处理
    hashed_password = get_password_hash(user_data.password)
    # 创建新用户对象
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name
    )
    # 保存到数据库
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return SuccessResponse(message="User registered successfully", data={"user_id": new_user.id})


@router.post("/auth/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录端点
    
    功能：验证用户凭据，验证通过后生成访问令牌和刷新令牌。
    
    Args:
        login_data (LoginRequest): 登录请求数据，包含用户名和密码
        db (Session): 数据库会话，通过依赖注入获取
    
    Returns:
        TokenResponse: 登录成功响应，包含访问令牌和刷新令牌
    
    Raises:
        HTTPException: 401 - 凭据无效；403 - 用户账户被禁用
    """
    # 根据用户名查询用户
    user = db.query(User).filter(User.username == login_data.username).first()

    # 验证用户存在且密码正确
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # 检查用户账户是否激活
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is inactive")

    # 生成访问令牌（包含用户ID、用户名、角色信息）
    access_token = create_access_token(
        data={"sub": user.id, "username": user.username, "role": user.role}
    )
    # 生成刷新令牌
    refresh_token = create_refresh_token(data={"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.get("/users/me", response_model=UserResponse)
async def get_current_user(db: Session = Depends(get_db), authorization: str = Query(...)):
    """
    获取当前登录用户信息端点
    
    功能：根据请求中的授权令牌获取当前登录用户的详细信息。
    
    Args:
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        UserResponse: 当前用户的详细信息
    
    Raises:
        HTTPException: 401 - 令牌无效；404 - 用户不存在
    """
    # 从授权头中提取令牌
    token = authorization.replace("Bearer ", "")
    # 验证令牌有效性
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 根据令牌中的用户ID查询用户信息
    user = db.query(User).filter(User.id == payload["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.get("/projects", response_model=List[ProjectResponse])
async def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    列出用户项目端点
    
    功能：获取当前登录用户的项目列表，支持分页。
    
    Args:
        skip (int): 跳过的记录数，用于分页，默认为0，最小值为0
        limit (int): 返回的最大记录数，默认为20，最大值为100
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        List[ProjectResponse]: 用户项目列表
    
    Raises:
        HTTPException: 401 - 令牌无效
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 查询当前用户的项目，应用分页
    projects = db.query(Project).filter(
        Project.user_id == payload["sub"]
    ).offset(skip).limit(limit).all()

    return projects


@router.post("/projects", response_model=ProjectResponse)
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    创建新项目端点
    
    功能：为当前登录用户创建一个新项目。
    
    Args:
        project_data (ProjectCreate): 项目创建数据，包含项目名称、描述等
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        ProjectResponse: 新创建的项目信息
    
    Raises:
        HTTPException: 401 - 令牌无效
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 创建新项目对象
    new_project = Project(
        name=project_data.name,
        description=project_data.description,
        user_id=payload["sub"],  # 将项目关联到当前用户
        visibility=project_data.visibility,
        tags=project_data.tags,
        settings=project_data.settings
    )
    # 保存到数据库
    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


@router.post("/projects/{project_id}/datasets", response_model=DatasetResponse)
async def upload_dataset(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    上传数据集端点
    
    功能：将数据文件上传到指定项目，支持 Excel、CSV、JSON 格式。
    系统会解析文件内容，提取列信息和预览数据。
    
    Args:
        project_id (str): 项目ID，指定数据集所属项目
        file (UploadFile): 上传的文件对象
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        DatasetResponse: 上传的数据集信息，包含列信息、预览数据等
    
    Raises:
        HTTPException: 401 - 令牌无效；404 - 项目不存在；400 - 不支持的文件类型；500 - 文件处理失败
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 验证项目存在且属于当前用户
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == payload["sub"]
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 获取文件扩展名并验证文件类型
    file_type = file.filename.split('.')[-1].lower()
    if file_type not in ['xlsx', 'xls', 'csv', 'json']:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # 读取上传的文件内容
    contents = await file.read()

    # 创建临时文件保存上传内容
    import tempfile
    import os
    with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{file_type}') as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        # 根据文件类型使用 pandas 读取数据
        if file_type in ['xlsx', 'xls']:
            df = pd.read_excel(tmp_path)
        elif file_type == 'csv':
            df = pd.read_csv(tmp_path)
        else:
            df = pd.read_json(tmp_path)

        # 提取列信息：列名、数据类型、是否可空、样本值
        column_info = []
        for col in df.columns:
            column_info.append(ColumnInfo(
                name=col,
                type=str(df[col].dtype),
                nullable=df[col].isna().any(),
                sample=df[col].dropna().head(5).tolist()
            ))

        # 创建数据集记录
        dataset = Dataset(
            name=file.filename,
            project_id=project_id,
            file_path=tmp_path,
            file_type=file_type,
            file_size=len(contents),
            row_count=len(df),
            column_count=len(df.columns),
            column_info=[ci.model_dump() for ci in column_info],
            preview_data=df.head(100).to_dict('records'),  # 保存前100行作为预览数据
            status='ready'
        )
        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        return dataset

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@router.get("/datasets/{dataset_id}")
async def get_dataset(
    dataset_id: str,
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    获取数据集详情端点
    
    功能：获取指定数据集的详细信息，包括列信息和预览数据。
    
    Args:
        dataset_id (str): 数据集ID
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        dict: 数据集详情，包含ID、名称、行数、列数、列信息和预览数据
    
    Raises:
        HTTPException: 401 - 令牌无效；404 - 数据集不存在
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 查询数据集，同时验证用户权限（通过项目关联）
    dataset = db.query(Dataset).join(Project).filter(
        Dataset.id == dataset_id,
        Project.user_id == payload["sub"]
    ).first()

    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    return {
        "id": dataset.id,
        "name": dataset.name,
        "row_count": dataset.row_count,
        "column_count": dataset.column_count,
        "column_info": dataset.column_info,
        "preview_data": dataset.preview_data
    }


@router.post("/analyses", response_model=AnalysisResponse)
async def create_analysis(
    analysis_data: AnalysisCreate,
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    创建分析任务端点
    
    功能：创建新的数据分析任务，任务将在后台异步执行。
    
    Args:
        analysis_data (AnalysisCreate): 分析任务创建数据，包含任务名称、类型、配置等
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        AnalysisResponse: 创建的分析任务信息
    
    Raises:
        HTTPException: 401 - 令牌无效；404 - 项目不存在
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 验证项目存在且属于当前用户
    project = db.query(Project).filter(
        Project.id == analysis_data.project_id,
        Project.user_id == payload["sub"]
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 创建分析任务记录
    analysis = Analysis(
        name=analysis_data.name,
        project_id=analysis_data.project_id,
        dataset_id=analysis_data.dataset_id,
        analysis_type=analysis_data.analysis_type,
        config=analysis_data.config,
        status='running',  # 初始状态为运行中
        progress=0
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # 异步启动分析任务
    import asyncio
    asyncio.create_task(run_analysis(analysis.id, db))

    return analysis


async def run_analysis(analysis_id: str, db: Session):
    """
    执行分析任务（后台异步任务）
    
    功能：在后台执行数据分析任务，支持多种分析类型（趋势分析、对比分析、
    分布分析、相关性分析、描述性统计）。分析完成后更新任务状态。
    
    Args:
        analysis_id (str): 分析任务ID
        db (Session): 数据库会话
    
    Note:
        这是一个异步后台任务，不应直接由客户端调用。
    """
    from datetime import datetime

    # 获取分析任务记录
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        return

    try:
        # 获取关联的数据集
        dataset = db.query(Dataset).filter(Dataset.id == analysis.dataset_id).first()
        if not dataset:
            raise ValueError("Dataset not found")

        # 根据数据集文件类型读取数据
        if dataset.file_type in ['xlsx', 'xls']:
            df = pd.read_excel(dataset.file_path)
        elif dataset.file_type == 'csv':
            df = pd.read_csv(dataset.file_path)
        else:
            df = pd.read_json(dataset.file_path)

        # 初始化统计分析仪
        analyzer = StatisticsAnalyzer()
        config = analysis.config

        # 根据分析类型执行相应的分析
        if analysis.analysis_type == 'trend':
            # 趋势分析：分析数据随时间或某个维度的变化趋势
            result = analyzer.trend_analysis(
                df,
                config.get('x_axis', df.columns[0]),
                config.get('y_axis', df.select_dtypes(include=[np.number]).columns[0] if len(df.select_dtypes(include=[np.number]).columns) > 0 else df.columns[0]),
                config.get('group_by')
            )
        elif analysis.analysis_type == 'comparison':
            # 对比分析：对比不同维度下的指标
            result = analyzer.comparison_analysis(
                df,
                config.get('dimensions', [df.columns[0]]),
                config.get('metric', df.select_dtypes(include=[np.number]).columns[0] if len(df.select_dtypes(include=[np.number]).columns) > 0 else df.columns[0])
            )
        elif analysis.analysis_type == 'distribution':
            # 分布分析：分析单列数据的分布情况
            result = analyzer.distribution_analysis(
                df,
                config.get('column', df.select_dtypes(include=[np.number]).columns[0] if len(df.select_dtypes(include=[np.number]).columns) > 0 else df.columns[0])
            )
        elif analysis.analysis_type == 'correlation':
            # 相关性分析：分析列之间的相关性
            result = analyzer.correlation_analysis(
                df,
                config.get('columns'),
                config.get('method', 'pearson')
            )
        else:
            # 默认执行描述性统计分析
            result = analyzer.descriptive_stats(df)

        # 更新分析任务状态为完成
        analysis.result = result
        analysis.status = 'completed'
        analysis.progress = 100
        analysis.completed_at = datetime.now()

        db.commit()

    except Exception as e:
        # 分析失败时更新状态并记录错误信息
        analysis.status = 'failed'
        analysis.error_message = str(e)
        db.commit()


@router.get("/visualization/types")
async def get_chart_types():
    """
    获取可用图表类型端点
    
    功能：返回系统支持的所有可视化图表类型及其说明。
    
    Returns:
        dict: 包含图表类型列表的字典，每种类型包含ID、名称和描述
    """
    return {
        "types": [
            {"id": "bar", "name": "柱状图", "description": "适用于对比分类数据"},
            {"id": "line", "name": "折线图", "description": "适用于展示趋势变化"},
            {"id": "pie", "name": "饼图", "description": "适用于展示占比关系"},
            {"id": "scatter", "name": "散点图", "description": "适用于展示相关性"},
            {"id": "radar", "name": "雷达图", "description": "适用于展示多维度对比"}
        ]
    }


@router.post("/reports", response_model=ReportResponse)
async def create_report(
    report_data: ReportCreate,
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    创建报告端点
    
    功能：基于分析结果创建数据报告。
    
    Args:
        report_data (ReportCreate): 报告创建数据，包含标题、项目ID、分析ID、内容等
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        ReportResponse: 创建的报告信息
    
    Raises:
        HTTPException: 401 - 令牌无效
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 创建报告记录
    report = Report(
        title=report_data.title,
        project_id=report_data.project_id,
        analysis_id=report_data.analysis_id,
        content=report_data.content,
        format=report_data.format,
        template=report_data.template
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report


@router.post("/chat/ai", response_model=ChatMessageResponse)
async def chat_ai(
    message_data: ChatMessageCreate,
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """
    AI 聊天端点
    
    功能：处理用户与 AI 的交互，包括意图识别、上下文管理和响应生成。
    支持多轮对话，可以关联项目和数据集进行数据相关的问答。
    
    Args:
        message_data (ChatMessageCreate): 聊天消息数据，包含消息内容、项目ID、会话ID等
        db (Session): 数据库会话，通过依赖注入获取
        authorization (str): 授权头信息，格式为 "Bearer <token>"
    
    Returns:
        ChatMessageResponse: AI 响应消息，包含会话ID、消息ID、内容、建议操作等
    
    Raises:
        HTTPException: 401 - 令牌无效；404 - 会话不存在
    """
    # 验证令牌
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 初始化聊天服务组件
    intent_classifier = IntentClassifier()
    conversation_manager = ConversationManager()
    response_generator = ResponseGenerator()

    # 获取项目ID和会话ID
    project_id = message_data.project_id or "default"
    conversation_id = message_data.conversation_id

    # 如果没有提供会话ID，创建新会话
    if not conversation_id:
        conversation = ChatConversation(
            project_id=project_id,
            user_id=payload["sub"],
            title=message_data.content[:50]  # 使用消息前50个字符作为会话标题
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        conversation_id = conversation.id
    else:
        # 验证现有会话存在
        conversation = db.query(ChatConversation).filter(
            ChatConversation.id == conversation_id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

    # 保存用户消息
    user_message = ChatMessage(
        conversation_id=conversation_id,
        role='user',
        content=message_data.content
    )
    db.add(user_message)
    db.commit()

    # 识别用户意图
    intent_result = intent_classifier.classify(message_data.content)

    # 构建上下文信息
    context = {
        'project_id': project_id,
        'dataset_ids': message_data.dataset_ids,
        'stats': {}
    }

    # 生成 AI 响应
    response_data = response_generator.generate(intent_result, context)

    # 保存 AI 响应消息
    assistant_message = ChatMessage(
        conversation_id=conversation_id,
        role='assistant',
        content=response_data['content'],
        metadata={'actions': response_data.get('actions', [])}
    )
    db.add(assistant_message)
    db.commit()

    return ChatMessageResponse(
        conversation_id=conversation_id,
        message_id=assistant_message.id,
        content=assistant_message.content,
        actions=response_data.get('actions', []),
        data_references=response_data.get('data_references', [])
    )
