"""
Dataset Service
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.dataset import Dataset
from app.schemas.dataset import DatasetCreate, DatasetUpdate
import hashlib
import os


class DatasetService:
    """Dataset Service"""

    @staticmethod
    def get_dataset_by_id(db: Session, dataset_id: str) -> Optional[Dataset]:
        return db.query(Dataset).filter(Dataset.id == dataset_id).first()

    @staticmethod
    def get_datasets_by_project(db: Session, project_id: str, skip: int = 0, limit: int = 100) -> List[Dataset]:
        return db.query(Dataset).filter(Dataset.project_id == project_id).offset(skip).limit(limit).all()

    @staticmethod
    def create_dataset(db: Session, dataset_data: DatasetCreate, file_path: str, file_type: str) -> Dataset:
        dataset = Dataset(
            name=dataset_data.name,
            description=dataset_data.description,
            project_id=dataset_data.project_id,
            file_path=file_path,
            file_type=file_type,
            status="pending"
        )
        db.add(dataset)
        db.commit()
        db.refresh(dataset)
        return dataset

    @staticmethod
    def update_dataset(db: Session, dataset_id: str, dataset_data: DatasetUpdate) -> Optional[Dataset]:
        dataset = DatasetService.get_dataset_by_id(db, dataset_id)
        if not dataset:
            return None
        update_data = dataset_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(dataset, field, value)
        db.commit()
        db.refresh(dataset)
        return dataset

    @staticmethod
    def delete_dataset(db: Session, dataset_id: str) -> bool:
        dataset = DatasetService.get_dataset_by_id(db, dataset_id)
        if dataset:
            db.delete(dataset)
            db.commit()
            if dataset.file_path and os.path.exists(dataset.file_path):
                os.remove(dataset.file_path)
            return True
        return False

    @staticmethod
    def update_dataset_metadata(db: Session, dataset_id: str, metadata: dict) -> Optional[Dataset]:
        dataset = DatasetService.get_dataset_by_id(db, dataset_id)
        if dataset:
            for field, value in metadata.items():
                if hasattr(dataset, field):
                    setattr(dataset, field, value)
            db.commit()
            db.refresh(dataset)
        return dataset

    @staticmethod
    def compute_file_hash(file_path: str) -> str:
        hash_obj = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except:
            return ""
