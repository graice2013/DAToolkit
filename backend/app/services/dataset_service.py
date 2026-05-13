"""
数据集服务模块（Dataset Service）

本模块提供了数据集管理相关的业务逻辑，包括：
    - 数据集查询（按ID查询、按项目查询数据集列表）
    - 数据集创建（关联上传文件路径和文件类型）
    - 数据集信息更新
    - 数据集删除（同时删除关联的物理文件）
    - 数据集元数据更新
    - 文件哈希计算（用于文件完整性校验和去重）

依赖：
    - SQLAlchemy ORM 用于数据库操作
    - app.models.dataset.Dataset 数据集数据模型
    - app.schemas.dataset 数据集相关的 Pydantic 模式
    - hashlib 用于计算文件 MD5 哈希值
    - os 用于文件系统操作
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.dataset import Dataset
from app.schemas.dataset import DatasetCreate, DatasetUpdate
import hashlib
import os


class DatasetService:
    """
    数据集服务类

    提供数据集 CRUD 操作和文件管理的静态方法集合。
    每个数据集归属于一个项目（通过 project_id 关联），
    并关联一个物理文件（通过 file_path 记录路径）。
    """

    @staticmethod
    def get_dataset_by_id(db: Session, dataset_id: str) -> Optional[Dataset]:
        """
        根据数据集ID查询数据集。

        Args:
            db: SQLAlchemy 数据库会话。
            dataset_id: 数据集唯一标识符（UUID字符串）。

        Returns:
            找到的数据集对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(Dataset).filter(Dataset.id == dataset_id).first()

    @staticmethod
    def get_datasets_by_project(db: Session, project_id: str, skip: int = 0, limit: int = 100) -> List[Dataset]:
        """
        查询指定项目下的数据集列表。

        支持分页查询。

        Args:
            db: SQLAlchemy 数据库会话。
            project_id: 项目唯一标识符。
            skip: 跳过的记录数（用于分页偏移），默认为 0。
            limit: 返回的最大记录数，默认为 100。

        Returns:
            该项目下的数据集列表，若没有数据集则返回空列表。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(Dataset).filter(Dataset.project_id == project_id).offset(skip).limit(limit).all()

    @staticmethod
    def create_dataset(db: Session, dataset_data: DatasetCreate, file_path: str, file_type: str) -> Dataset:
        """
        创建新数据集。

        将数据集元数据写入数据库，并关联上传的物理文件路径。
        新建数据集的初始状态为 "pending"（待处理）。

        Args:
            db: SQLAlchemy 数据库会话。
            dataset_data: 数据集创建数据（Pydantic 模式），包含
                          name、description、project_id 等字段。
            file_path: 上传文件在服务器上的存储路径。
            file_type: 文件类型（如 "csv"、"excel"、"json" 等）。

        Returns:
            新创建的数据集对象（已包含数据库生成的 id 和时间戳）。

        Raises:
            sqlalchemy.exc.IntegrityError: 当关联的项目不存在时可能抛出。
        """
        dataset = Dataset(
            name=dataset_data.name,
            description=dataset_data.description,
            project_id=dataset_data.project_id,
            file_path=file_path,       # 存储文件路径
            file_type=file_type,       # 存储文件类型
            status="pending"           # 初始状态设为待处理
        )
        db.add(dataset)
        db.commit()
        db.refresh(dataset)
        return dataset

    @staticmethod
    def update_dataset(db: Session, dataset_id: str, dataset_data: DatasetUpdate) -> Optional[Dataset]:
        """
        更新数据集信息。

        仅更新用户实际提供的字段，未提供的字段保持不变。

        Args:
            db: SQLAlchemy 数据库会话。
            dataset_id: 要更新的数据集唯一标识符。
            dataset_data: 数据集更新数据（Pydantic 模式），仅包含需要更新的字段。

        Returns:
            更新后的数据集对象，若数据集不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        dataset = DatasetService.get_dataset_by_id(db, dataset_id)
        if not dataset:
            return None
        # 仅提取用户实际设置了值的字段
        update_data = dataset_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(dataset, field, value)
        db.commit()
        db.refresh(dataset)
        return dataset

    @staticmethod
    def delete_dataset(db: Session, dataset_id: str) -> bool:
        """
        删除数据集。

        物理删除数据库记录，同时删除关联的物理文件（如果文件存在）。

        Args:
            db: SQLAlchemy 数据库会话。
            dataset_id: 要删除的数据集唯一标识符。

        Returns:
            删除成功返回 True，数据集不存在返回 False。

        Raises:
            sqlalchemy.exc.IntegrityError: 当数据集下存在关联数据时可能抛出。
            OSError: 当文件删除失败时可能抛出（通常被静默处理）。
        """
        dataset = DatasetService.get_dataset_by_id(db, dataset_id)
        if dataset:
            db.delete(dataset)  # 从数据库中删除记录
            db.commit()
            # 同时删除关联的物理文件
            if dataset.file_path and os.path.exists(dataset.file_path):
                os.remove(dataset.file_path)  # 删除服务器上的文件
            return True
        return False

    @staticmethod
    def update_dataset_metadata(db: Session, dataset_id: str, metadata: dict) -> Optional[Dataset]:
        """
        更新数据集元数据。

        通过传入的字典批量更新数据集的属性字段，仅更新数据集模型中
        实际存在的属性，忽略不存在的字段。

        Args:
            db: SQLAlchemy 数据库会话。
            dataset_id: 数据集唯一标识符。
            metadata: 元数据字典，键为字段名，值为字段值。

        Returns:
            更新后的数据集对象，若数据集不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        dataset = DatasetService.get_dataset_by_id(db, dataset_id)
        if dataset:
            for field, value in metadata.items():
                if hasattr(dataset, field):  # 仅更新模型中存在的属性
                    setattr(dataset, field, value)
            db.commit()
            db.refresh(dataset)
        return dataset

    @staticmethod
    def compute_file_hash(file_path: str) -> str:
        """
        计算文件的 MD5 哈希值。

        以流式方式读取文件（每次 4096 字节），适用于大文件处理。
        可用于文件完整性校验和重复文件检测。

        Args:
            file_path: 文件的绝对路径。

        Returns:
            文件的 MD5 哈希值（32位十六进制字符串），
            若文件读取失败则返回空字符串。

        Raises:
            无显式异常，所有 IO 错误被捕获并返回空字符串。
        """
        hash_obj = hashlib.md5()  # 创建 MD5 哈希对象
        try:
            with open(file_path, "rb") as f:
                # 分块读取文件，避免一次性加载大文件到内存
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)  # 逐块更新哈希值
            return hash_obj.hexdigest()  # 返回十六进制哈希字符串
        except:
            return ""  # 文件读取失败时返回空字符串
