"""
API v1 Router
Main API Router
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
import pandas as pd
import numpy as np

from app.database import get_db
from app.schemas import (
    SuccessResponse, TokenResponse, LoginRequest, UserCreate, UserResponse,
    ProjectCreate, ProjectUpdate, ProjectResponse,
    DatasetCreate, DatasetResponse, ColumnInfo,
    AnalysisCreate, AnalysisResponse,
    ReportCreate, ReportResponse,
    ChatMessageCreate, ChatMessageResponse, ConversationResponse
)
from app.core.security import (
    verify_password, get_password_hash, create_access_token, create_refresh_token, verify_token
)
from app.models import User, Project, Dataset, Analysis, Report, ChatConversation, ChatMessage
from app.services.analysis_service import StatisticsAnalyzer
from app.services.chat_service import IntentClassifier, ConversationManager, ResponseGenerator

router = APIRouter()


@router.get("/")
async def root():
    """Root endpoint"""
    return {"message": "DataMind API v1", "version": "1.0.0"}


@router.post("/auth/register", response_model=SuccessResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register new user"""
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")

    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return SuccessResponse(message="User registered successfully", data={"user_id": new_user.id})


@router.post("/auth/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Login user"""
    user = db.query(User).filter(User.username == login_data.username).first()

    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is inactive")

    access_token = create_access_token(
        data={"sub": user.id, "username": user.username, "role": user.role}
    )
    refresh_token = create_refresh_token(data={"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.get("/users/me", response_model=UserResponse)
async def get_current_user(db: Session = Depends(get_db), authorization: str = Query(...)):
    """Get current user"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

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
    """List user projects"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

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
    """Create new project"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    new_project = Project(
        name=project_data.name,
        description=project_data.description,
        user_id=payload["sub"],
        visibility=project_data.visibility,
        tags=project_data.tags,
        settings=project_data.settings
    )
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
    """Upload dataset to project"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == payload["sub"]
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    file_type = file.filename.split('.')[-1].lower()
    if file_type not in ['xlsx', 'xls', 'csv', 'json']:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    contents = await file.read()

    import tempfile
    import os
    with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{file_type}') as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        if file_type in ['xlsx', 'xls']:
            df = pd.read_excel(tmp_path)
        elif file_type == 'csv':
            df = pd.read_csv(tmp_path)
        else:
            df = pd.read_json(tmp_path)

        column_info = []
        for col in df.columns:
            column_info.append(ColumnInfo(
                name=col,
                type=str(df[col].dtype),
                nullable=df[col].isna().any(),
                sample=df[col].dropna().head(5).tolist()
            ))

        dataset = Dataset(
            name=file.filename,
            project_id=project_id,
            file_path=tmp_path,
            file_type=file_type,
            file_size=len(contents),
            row_count=len(df),
            column_count=len(df.columns),
            column_info=[ci.model_dump() for ci in column_info],
            preview_data=df.head(100).to_dict('records'),
            status='ready'
        )
        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        return dataset

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@router.get("/datasets/{dataset_id}")
async def get_dataset(
    dataset_id: str,
    db: Session = Depends(get_db),
    authorization: str = Query(...)
):
    """Get dataset details"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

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
    """Create new analysis task"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    project = db.query(Project).filter(
        Project.id == analysis_data.project_id,
        Project.user_id == payload["sub"]
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    analysis = Analysis(
        name=analysis_data.name,
        project_id=analysis_data.project_id,
        dataset_id=analysis_data.dataset_id,
        analysis_type=analysis_data.analysis_type,
        config=analysis_data.config,
        status='running',
        progress=0
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    import asyncio
    asyncio.create_task(run_analysis(analysis.id, db))

    return analysis


async def run_analysis(analysis_id: str, db: Session):
    """Run analysis task"""
    from datetime import datetime

    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        return

    try:
        dataset = db.query(Dataset).filter(Dataset.id == analysis.dataset_id).first()
        if not dataset:
            raise ValueError("Dataset not found")

        if dataset.file_type in ['xlsx', 'xls']:
            df = pd.read_excel(dataset.file_path)
        elif dataset.file_type == 'csv':
            df = pd.read_csv(dataset.file_path)
        else:
            df = pd.read_json(dataset.file_path)

        analyzer = StatisticsAnalyzer()
        config = analysis.config

        if analysis.analysis_type == 'trend':
            result = analyzer.trend_analysis(
                df,
                config.get('x_axis', df.columns[0]),
                config.get('y_axis', df.select_dtypes(include=[np.number]).columns[0] if len(df.select_dtypes(include=[np.number]).columns) > 0 else df.columns[0]),
                config.get('group_by')
            )
        elif analysis.analysis_type == 'comparison':
            result = analyzer.comparison_analysis(
                df,
                config.get('dimensions', [df.columns[0]]),
                config.get('metric', df.select_dtypes(include=[np.number]).columns[0] if len(df.select_dtypes(include=[np.number]).columns) > 0 else df.columns[0])
            )
        elif analysis.analysis_type == 'distribution':
            result = analyzer.distribution_analysis(
                df,
                config.get('column', df.select_dtypes(include=[np.number]).columns[0] if len(df.select_dtypes(include=[np.number]).columns) > 0 else df.columns[0])
            )
        elif analysis.analysis_type == 'correlation':
            result = analyzer.correlation_analysis(
                df,
                config.get('columns'),
                config.get('method', 'pearson')
            )
        else:
            result = analyzer.descriptive_stats(df)

        analysis.result = result
        analysis.status = 'completed'
        analysis.progress = 100
        analysis.completed_at = datetime.now()

        db.commit()

    except Exception as e:
        analysis.status = 'failed'
        analysis.error_message = str(e)
        db.commit()


@router.get("/visualization/types")
async def get_chart_types():
    """Get available chart types"""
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
    """Create new report"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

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
    """AI chat endpoint"""
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    intent_classifier = IntentClassifier()
    conversation_manager = ConversationManager()
    response_generator = ResponseGenerator()

    project_id = message_data.project_id or "default"
    conversation_id = message_data.conversation_id

    if not conversation_id:
        conversation = ChatConversation(
            project_id=project_id,
            user_id=payload["sub"],
            title=message_data.content[:50]
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        conversation_id = conversation.id
    else:
        conversation = db.query(ChatConversation).filter(
            ChatConversation.id == conversation_id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

    user_message = ChatMessage(
        conversation_id=conversation_id,
        role='user',
        content=message_data.content
    )
    db.add(user_message)
    db.commit()

    intent_result = intent_classifier.classify(message_data.content)

    context = {
        'project_id': project_id,
        'dataset_ids': message_data.dataset_ids,
        'stats': {}
    }

    response_data = response_generator.generate(intent_result, context)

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
