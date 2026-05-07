"""
Project Service
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    """Project Service"""

    @staticmethod
    def get_project_by_id(db: Session, project_id: str) -> Optional[Project]:
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def get_project_by_user(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[Project]:
        return db.query(Project).filter(Project.user_id == user_id).offset(skip).limit(limit).all()

    @staticmethod
    def create_project(db: Session, project_data: ProjectCreate, user_id: str) -> Project:
        project = Project(**project_data.model_dump())
        project.user_id = user_id
        db.add(project)
        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def update_project(db: Session, project_id: str, project_data: ProjectUpdate) -> Optional[Project]:
        project = ProjectService.get_project_by_id(db, project_id)
        if not project:
            return None
        update_data = project_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)
        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def delete_project(db: Session, project_id: str) -> bool:
        project = ProjectService.get_project_by_id(db, project_id)
        if project:
            db.delete(project)
            db.commit()
            return True
        return False

    @staticmethod
    def is_project_owner(db: Session, project_id: str, user_id: str) -> bool:
        project = ProjectService.get_project_by_id(db, project_id)
        if not project:
            return False
        return project.user_id == user_id
