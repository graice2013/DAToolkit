"""
API v1 单元测试

测试所有 v1 版本的 API 端点，包括：
- 系统接口 (system)
- 认证接口 (auth)
- 项目接口 (projects)
- 数据集接口 (datasets)
- 分析接口 (analysis)
- 对话接口 (chat)
- 报告接口 (reports)
- 图表接口 (charts)
"""

import pytest
from fastapi.testclient import TestClient


# ==================== 系统接口测试 ====================

class TestSystemAPI:
    """系统管理 API 测试"""

    def test_health_check(self, client: TestClient):
        """测试健康检查端点"""
        response = client.get("/api/v1/system/health")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "healthy"

    def test_system_info(self, client: TestClient):
        """测试系统信息端点"""
        response = client.get("/api/v1/system/info")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "name" in data["data"]
        assert "version" in data["data"]

    def test_system_status(self, client: TestClient):
        """测试系统状态端点"""
        response = client.get("/api/v1/system/status")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "components" in data["data"]


# ==================== 认证接口测试 ====================

class TestAuthAPI:
    """认证 API 测试"""

    def test_register_success(self, client: TestClient):
        """测试用户注册成功"""
        response = client.post("/api/v1/auth/register", json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "newpass123"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "user_id" in data["data"]

    def test_register_duplicate_username(self, client: TestClient, test_user):
        """测试重复用户名注册失败"""
        response = client.post("/api/v1/auth/register", json={
            "username": "testuser",
            "email": "another@example.com",
            "password": "password123"
        })
        assert response.status_code == 400

    def test_login_success(self, client: TestClient, test_user, test_user_password):
        """测试用户登录成功"""
        response = client.post("/api/v1/auth/login", json={
            "username": "testuser",
            "password": test_user_password
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]

    def test_login_invalid_credentials(self, client: TestClient):
        """测试无效凭据登录失败"""
        response = client.post("/api/v1/auth/login", json={
            "username": "nonexistent",
            "password": "wrongpass"
        })
        assert response.status_code == 401

    def test_get_me_authenticated(self, client: TestClient, auth_headers, test_user):
        """测试获取当前用户信息（已认证）"""
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["username"] == "testuser"

    def test_get_me_unauthenticated(self, client: TestClient):
        """测试获取当前用户信息（未认证）"""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401

    def test_refresh_token_success(self, client: TestClient, auth_tokens):
        """测试刷新令牌成功"""
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": auth_tokens["refresh_token"]
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]


# ==================== 项目接口测试 ====================

class TestProjectsAPI:
    """项目管理 API 测试"""

    def test_list_projects_empty(self, client: TestClient, auth_headers):
        """测试获取空项目列表"""
        response = client.get("/api/v1/projects", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["items"] == []
        assert data["data"]["total"] == 0

    def test_create_project_success(self, client: TestClient, auth_headers):
        """测试创建项目成功"""
        response = client.post("/api/v1/projects", headers=auth_headers, json={
            "name": "Test Project",
            "description": "Test description"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["name"] == "Test Project"

    def test_create_project_unauthenticated(self, client: TestClient):
        """测试未认证创建项目失败"""
        response = client.post("/api/v1/projects", json={
            "name": "Test Project"
        })
        assert response.status_code == 401

    def test_get_project_success(self, client: TestClient, auth_headers, test_project):
        """测试获取项目详情成功"""
        response = client.get(f"/api/v1/projects/{test_project.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == test_project.id

    def test_get_project_not_found(self, client: TestClient, auth_headers):
        """测试获取不存在的项目"""
        response = client.get("/api/v1/projects/nonexistent-id", headers=auth_headers)
        assert response.status_code == 404

    def test_update_project_success(self, client: TestClient, auth_headers, test_project):
        """测试更新项目成功"""
        response = client.put(f"/api/v1/projects/{test_project.id}", headers=auth_headers, json={
            "name": "Updated Project Name"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["name"] == "Updated Project Name"

    def test_delete_project_success(self, client: TestClient, auth_headers, test_project):
        """测试删除项目成功"""
        response = client.delete(f"/api/v1/projects/{test_project.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_access_other_user_project(self, client: TestClient, second_user_auth_headers, test_project):
        """测试访问其他用户的项目"""
        response = client.get(f"/api/v1/projects/{test_project.id}", headers=second_user_auth_headers)
        assert response.status_code == 403


# ==================== 数据集接口测试 ====================

class TestDatasetsAPI:
    """数据集管理 API 测试"""

    def test_list_datasets(self, client: TestClient, auth_headers, test_project):
        """测试获取数据集列表"""
        response = client.get(f"/api/v1/datasets?project_id={test_project.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "items" in data["data"]

    def test_get_dataset_success(self, client: TestClient, auth_headers, test_dataset):
        """测试获取数据集详情成功"""
        response = client.get(f"/api/v1/datasets/{test_dataset.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == test_dataset.id

    def test_update_dataset_success(self, client: TestClient, auth_headers, test_dataset):
        """测试更新数据集成功"""
        response = client.put(f"/api/v1/datasets/{test_dataset.id}", headers=auth_headers, json={
            "name": "Updated Dataset Name"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_delete_dataset_success(self, client: TestClient, auth_headers, test_dataset):
        """测试删除数据集成功"""
        response = client.delete(f"/api/v1/datasets/{test_dataset.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


# ==================== 分析接口测试 ====================

class TestAnalysisAPI:
    """数据分析 API 测试"""

    def test_list_analyses(self, client: TestClient, auth_headers, test_project):
        """测试获取分析任务列表"""
        response = client.get(f"/api/v1/analysis?project_id={test_project.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "items" in data["data"]

    def test_create_analysis_success(self, client: TestClient, auth_headers, test_project, test_dataset):
        """测试创建分析任务成功"""
        response = client.post("/api/v1/analysis", headers=auth_headers, json={
            "project_id": test_project.id,
            "dataset_id": test_dataset.id,
            "analysis_type": "descriptive_stats",
            "name": "Test Analysis",
            "config": {}
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_get_analysis_success(self, client: TestClient, auth_headers, test_analysis):
        """测试获取分析任务详情成功"""
        response = client.get(f"/api/v1/analysis/{test_analysis.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == test_analysis.id

    def test_delete_analysis_success(self, client: TestClient, auth_headers, test_analysis):
        """测试删除分析任务成功"""
        response = client.delete(f"/api/v1/analysis/{test_analysis.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


# ==================== 对话接口测试 ====================

class TestChatAPI:
    """AI 对话 API 测试"""

    def test_list_conversations(self, client: TestClient, auth_headers):
        """测试获取会话列表"""
        response = client.get("/api/v1/chat/conversations", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "items" in data["data"]

    def test_create_conversation_success(self, client: TestClient, auth_headers):
        """测试创建会话成功"""
        response = client.post("/api/v1/chat/conversations", headers=auth_headers, json={
            "title": "Test Conversation"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_send_message(self, client: TestClient, auth_headers):
        """测试发送消息"""
        # 先创建会话
        conv_response = client.post("/api/v1/chat/conversations", headers=auth_headers, json={})
        conv_id = conv_response.json()["data"]["id"]
        
        # 发送消息
        response = client.post("/api/v1/chat/messages", headers=auth_headers, json={
            "conversation_id": conv_id,
            "content": "Hello, AI!"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


# ==================== 报告接口测试 ====================

class TestReportsAPI:
    """报告管理 API 测试"""

    def test_list_templates(self, client: TestClient, auth_headers):
        """测试获取报告模板列表"""
        response = client.get("/api/v1/reports/templates", headers=auth_headers)
        assert response.status_code == 200

    def test_list_reports(self, client: TestClient, auth_headers):
        """测试获取报告列表"""
        response = client.get("/api/v1/reports", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "items" in data["data"]

    def test_get_report_success(self, client: TestClient, auth_headers, test_report):
        """测试获取报告详情成功"""
        response = client.get(f"/api/v1/reports/{test_report.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_delete_report_success(self, client: TestClient, auth_headers, test_report):
        """测试删除报告成功"""
        response = client.delete(f"/api/v1/reports/{test_report.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


# ==================== 图表接口测试 ====================

class TestChartsAPI:
    """图表生成 API 测试"""

    def test_list_chart_types(self, client: TestClient, auth_headers):
        """测试获取图表类型列表"""
        response = client.get("/api/v1/charts/types", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "types" in data

    def test_generate_chart_success(self, client: TestClient, auth_headers):
        """测试生成图表成功"""
        response = client.post("/api/v1/charts/generate", headers=auth_headers, json={
            "chart_type": "bar",
            "data": {
                "categories": ["A", "B", "C"],
                "values": [10, 20, 30]
            },
            "format": "png"
        })
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"

    def test_generate_chart_invalid_type(self, client: TestClient, auth_headers):
        """测试无效图表类型"""
        response = client.post("/api/v1/charts/generate", headers=auth_headers, json={
            "chart_type": "invalid_type",
            "data": {},
            "format": "png"
        })
        assert response.status_code == 400


# ==================== 根路径测试 ====================

class TestRootEndpoints:
    """根路径端点测试"""

    def test_root_endpoint(self, client: TestClient):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data

    def test_health_endpoint(self, client: TestClient):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
