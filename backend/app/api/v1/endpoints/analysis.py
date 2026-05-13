"""
数据分析 API 模块 (v1)

提供数据分析任务的 REST 接口：
- 获取分析任务列表
- 获取分析任务详情
- 创建分析任务
- 更新分析任务
- 删除分析任务
- 执行分析任务
- 导出分析图表
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

import pandas as pd
import os

from app.database import get_db
from app.schemas.analysis import AnalysisCreate, AnalysisUpdate, AnalysisResponse
from app.schemas.common import SuccessResponse
from app.services.analysis_service import AnalysisService
from app.services.dataset_service import DatasetService
from app.services.project_service import ProjectService
from app.models.user import User
from app.api.deps import get_current_user
from app.visualization.chart_generator import ChartGenerator

router = APIRouter()


def run_analysis_background(db: Session, analysis_id: str, dataset_file_path: str):
    """后台执行分析任务"""
    try:
        if dataset_file_path.endswith(".csv") or dataset_file_path.endswith(".tsv"):
            df = pd.read_csv(dataset_file_path)
        elif dataset_file_path.endswith(".xlsx") or dataset_file_path.endswith(".xls"):
            df = pd.read_excel(dataset_file_path)
        else:
            df = pd.DataFrame()

        AnalysisService.execute_analysis(db, analysis_id, df)
    except Exception as e:
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if analysis:
            analysis.status = "failed"
            analysis.error_message = str(e)
            db.commit()


@router.get("", response_model=SuccessResponse, summary="获取分析任务列表")
def list_analyses(
    project_id: str,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定项目下的分析任务列表
    
    - **project_id**: 项目ID（必填）
    - **skip**: 分页偏移量，默认 0
    - **limit**: 每页最大数量，默认 100
    """
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    analyses = AnalysisService.get_analyses_by_project(db, project_id, skip, limit)
    return SuccessResponse(
        data={
            "items": [AnalysisResponse.model_validate(a).model_dump() for a in analyses],
            "total": len(analyses)
        }
    )


@router.get("/{analysis_id}", response_model=SuccessResponse, summary="获取分析任务详情")
def get_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定分析任务的详细信息
    
    - **analysis_id**: 分析任务ID
    """
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=AnalysisResponse.model_validate(analysis).model_dump())


@router.post("", response_model=SuccessResponse, summary="创建分析任务")
def create_analysis(
    analysis_data: AnalysisCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建并执行新的分析任务
    
    - **project_id**: 所属项目ID（必填）
    - **dataset_id**: 关联数据集ID（可选）
    - **analysis_type**: 分析类型（必填）
    - **config**: 分析配置参数（可选）
    """
    if not ProjectService.is_project_owner(db, analysis_data.project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    dataset_file_path = None
    if analysis_data.dataset_id:
        dataset = DatasetService.get_dataset_by_id(db, analysis_data.dataset_id)
        if not dataset:
            raise HTTPException(status_code=404, detail="Dataset not found")
        dataset_file_path = dataset.file_path

    analysis = AnalysisService.create_analysis(db, analysis_data)

    if dataset_file_path and os.path.exists(dataset_file_path):
        background_tasks.add_task(run_analysis_background, db, analysis.id, dataset_file_path)

    return SuccessResponse(
        message="Analysis created successfully",
        data=AnalysisResponse.model_validate(analysis).model_dump()
    )


@router.put("/{analysis_id}", response_model=SuccessResponse, summary="更新分析任务")
def update_analysis(
    analysis_id: str,
    analysis_data: AnalysisUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新指定分析任务
    
    - **analysis_id**: 分析任务ID
    - **analysis_type**: 分析类型（可选）
    - **config**: 分析配置参数（可选）
    - **status**: 任务状态（可选）
    """
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    updated = AnalysisService.update_analysis(db, analysis_id, analysis_data)
    return SuccessResponse(
        message="Analysis updated successfully",
        data=AnalysisResponse.model_validate(updated).model_dump()
    )


@router.delete("/{analysis_id}", response_model=SuccessResponse, summary="删除分析任务")
def delete_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除指定分析任务
    
    - **analysis_id**: 分析任务ID
    """
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    AnalysisService.delete_analysis(db, analysis_id)
    return SuccessResponse(message="Analysis deleted successfully")


@router.post("/{analysis_id}/execute", response_model=SuccessResponse, summary="执行分析任务")
def execute_analysis(
    analysis_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    重新执行指定分析任务
    
    - **analysis_id**: 分析任务ID
    """
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not analysis.dataset_id:
        raise HTTPException(status_code=400, detail="No dataset associated with this analysis")

    dataset = DatasetService.get_dataset_by_id(db, analysis.dataset_id)
    if not dataset or not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    analysis.status = "running"
    analysis.progress = 0
    db.commit()

    background_tasks.add_task(run_analysis_background, db, analysis.id, dataset.file_path)

    return SuccessResponse(
        message="Analysis execution started",
        data=AnalysisResponse.model_validate(analysis).model_dump()
    )


@router.get("/{analysis_id}/chart", summary="导出分析图表")
def export_analysis_chart(
    analysis_id: str,
    format: str = Query("png", description="输出格式: png, svg, pdf"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    导出分析结果为学术风格图表
    
    - **analysis_id**: 分析任务ID
    - **format**: 输出格式，支持 png/svg/pdf，默认 png
    """
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis has not completed yet")

    if not analysis.result:
        raise HTTPException(status_code=400, detail="No analysis result available")

    format = format.lower().strip()
    if format not in ("png", "svg", "pdf"):
        raise HTTPException(status_code=400, detail="Unsupported format. Use png, svg, or pdf.")

    image_bytes = ChartGenerator.generate_chart(
        analysis_type=analysis.analysis_type,
        result=analysis.result,
        output_format=format,
    )

    if not image_bytes:
        raise HTTPException(status_code=500, detail="Failed to generate chart for this analysis type")

    mime_types = {
        "png": "image/png",
        "svg": "image/svg+xml",
        "pdf": "application/pdf",
    }

    filename = f"analysis_{analysis_id[:8]}_{analysis.analysis_type}.{format}"

    return Response(
        content=image_bytes,
        media_type=mime_types[format],
        headers={
            "Content-Disposition": f'inline; filename="{filename}"'
        }
    )
