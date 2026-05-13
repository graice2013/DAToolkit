"""
测试配置模块（Test Configuration）

本模块提供 pytest 测试所需的全局 fixtures，包括：
- 测试数据库（SQLite 内存数据库）
- 数据库会话管理
- FastAPI 测试客户端
- 认证辅助工具（创建测试用户、生成认证头）
- 测试数据 fixtures（用户、项目、数据集、分析任务、报告）

所有测试文件共享此 conftest.py 中定义的 fixtures。
"""

import pytest
import time
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.core.security import get_password_hash, create_access_token, create_refresh_token
from app.models.user import User
from app.models.project import Project
from app.models.dataset import Dataset
from app.models.analysis import Analysis
from app.models.report import Report
from datetime import datetime

# ==================== 测试数据库配置 ====================
# 使用 SQLite 文件数据库（而非纯内存数据库），因为 TestClient 在独立线程中
# 运行请求，纯内存数据库 (:memory:) 无法跨线程共享。
# 使用 tempfile 确保每次运行使用独立的测试数据库。
import tempfile
import os

_test_db_path = os.path.join(tempfile.gettempdir(), "test_datamind.db")
SQLALCHEMY_TEST_URL = f"sqlite:///{_test_db_path}"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ==================== 数据库依赖覆盖 ====================
# 覆盖 FastAPI 的 get_db 依赖，使用测试数据库
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


# ==================== 数据库生命周期 Fixtures ====================
@pytest.fixture(autouse=True)
def setup_db():
    """
    自动执行的数据库初始化 fixture。

    在每个测试用例执行前创建所有表结构，
    测试结束后删除所有表，确保测试间完全隔离。
    """
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    """
    提供独立的数据库会话 fixture。

    用于在测试中直接操作数据库（创建测试数据等）。
    测试结束后自动关闭会话。
    """
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==================== 测试客户端 Fixture ====================
@pytest.fixture
def client():
    """
    提供 FastAPI 测试客户端 fixture。

    TestClient 模拟 HTTP 请求，无需启动实际服务器。
    """
    return TestClient(app)


# ==================== 认证辅助 Fixtures ====================
@pytest.fixture
def test_user(db_session):
    """
    创建测试用户 fixture。

    创建一个标准的测试用户，包含完整的用户信息。
    可在需要认证的测试中直接使用。
    """
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash=get_password_hash("testpass123"),
        full_name="Test User",
        role="user",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_user_password():
    """返回测试用户的明文密码，供登录测试使用。"""
    return "testpass123"


@pytest.fixture
def auth_headers(test_user):
    """
    生成认证请求头 fixture。

    使用测试用户的信息创建 JWT 访问令牌，
    返回可直接用于 requests 的 Authorization 头。
    """
    token = create_access_token(data={"sub": test_user.id})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_tokens(test_user):
    """
    生成访问令牌和刷新令牌 fixture。

    返回包含 access_token 和 refresh_token 的字典，
    用于需要两种令牌的测试场景。
    """
    access_token = create_access_token(data={"sub": test_user.id})
    refresh_token = create_refresh_token(data={"sub": test_user.id})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
    }


# ==================== 测试数据 Fixtures ====================
@pytest.fixture
def test_project(db_session, test_user):
    """
    创建测试项目 fixture。

    创建一个归属于测试用户的项目。
    """
    project = Project(
        name="Test Project",
        description="A test project for unit testing",
        user_id=test_user.id,
        visibility="private",
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    return project


@pytest.fixture
def test_dataset(db_session, test_project):
    """
    创建测试数据集 fixture。

    创建一个归属于测试项目的数据集，不包含实际文件。
    """
    dataset = Dataset(
        name="Test Dataset",
        description="A test dataset for unit testing",
        project_id=test_project.id,
        file_path="/tmp/test_data.csv",
        file_type="csv",
        file_size=1024,
        row_count=100,
        column_count=5,
        column_info=[
            {"name": "id", "type": "integer"},
            {"name": "name", "type": "string"},
            {"name": "value", "type": "float"},
            {"name": "category", "type": "string"},
            {"name": "date", "type": "datetime"},
        ],
        status="ready",
    )
    db_session.add(dataset)
    db_session.commit()
    db_session.refresh(dataset)
    return dataset


@pytest.fixture
def test_analysis(db_session, test_project, test_dataset):
    """
    创建测试分析任务 fixture。

    创建一个已完成的测试分析任务，包含模拟的分析结果。
    """
    analysis = Analysis(
        name="Test Analysis",
        project_id=test_project.id,
        dataset_id=test_dataset.id,
        analysis_type="descriptive_stats",
        config={"columns": ["value", "category"]},
        result={
            "summary": "Test summary",
            "stats": {"mean": 42.5, "std": 3.2, "count": 100},
        },
        summary="This is a test analysis summary.",
        status="completed",
        progress=100,
        execution_time=1.5,
    )
    db_session.add(analysis)
    db_session.commit()
    db_session.refresh(analysis)
    return analysis


@pytest.fixture
def test_report(db_session, test_analysis):
    """
    创建测试报告 fixture。

    创建一个已完成的测试报告，关联到测试分析任务。
    """
    report = Report(
        analysis_id=test_analysis.id,
        name="Test Report",
        format="html",
        content={
            "title": "Test Report",
            "sections": [
                {"heading": "Summary", "content": "Test summary content"},
                {"heading": "Statistics", "content": "Mean: 42.5, Std: 3.2"},
            ],
        },
        status="completed",
    )
    db_session.add(report)
    db_session.commit()
    db_session.refresh(report)
    return report


@pytest.fixture
def second_user(db_session):
    """
    创建第二个测试用户 fixture。

    用于测试跨用户权限隔离（如项目访问控制）。
    """
    user = User(
        username="otheruser",
        email="other@example.com",
        password_hash=get_password_hash("otherpass456"),
        full_name="Other User",
        role="user",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def second_user_auth_headers(second_user):
    """
    生成第二个用户的认证请求头 fixture。

    用于测试不同用户之间的权限隔离。
    """
    token = create_access_token(data={"sub": second_user.id})
    return {"Authorization": f"Bearer {token}"}
