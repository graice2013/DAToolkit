"""
Analysis API
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.analysis import AnalysisCreate, AnalysisUpdate, AnalysisResponse
from app.schemas.common import SuccessResponse
from app.services.analysis_service import AnalysisService
from app.services.dataset_service import DatasetService
from app.services.project_service import ProjectService
from app.models.user import User
from app.api.deps import get_current_user
import pandas as pd
import os

router = APIRouter(prefix="/analysis", tags=["Analysis"])


def run_analysis_background(db: Session, analysis_id: str, dataset_file_path: str):
    """Background task for analysis execution"""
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


@router.get("", response_model=SuccessResponse)
def list_analyses(
        project_id: str,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """List Analyses"""
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    analyses = AnalysisService.get_analyses_by_project(db, project_id, skip, limit)
    return SuccessResponse(
        data={
            "items": [AnalysisResponse.model_validate(a).model_dump() for a in analyses],
            "total": len(analyses)
        }
    )


@router.get("/{analysis_id}", response_model=SuccessResponse)
def get_analysis(
        analysis_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Get Analysis by ID"""
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=AnalysisResponse.model_validate(analysis).model_dump())


@router.post("", response_model=SuccessResponse)
def create_analysis(
        analysis_data: AnalysisCreate,
        background_tasks: BackgroundTasks,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Create and Execute Analysis"""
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


@router.put("/{analysis_id}", response_model=SuccessResponse)
def update_analysis(
        analysis_id: str,
        analysis_data: AnalysisUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Update Analysis"""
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


@router.delete("/{analysis_id}", response_model=SuccessResponse)
def delete_analysis(
        analysis_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Delete Analysis"""
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    AnalysisService.delete_analysis(db, analysis_id)
    return SuccessResponse(message="Analysis deleted successfully")


@router.post("/{analysis_id}/execute", response_model=SuccessResponse)
def execute_analysis(
        analysis_id: str,
        background_tasks: BackgroundTasks,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Execute Analysis"""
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
