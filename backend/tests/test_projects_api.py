"""
项目 API 单元测试（Projects API Tests）

测试项目管理相关的 API 端点：
- GET    /api/projects       - 获取项目列表
- GET    /api/projects/{id}  - 获取项目详情
- POST   /api/projects       - 创建项目
- PUT    /api/projects/{id}  - 更新项目
- DELETE /api/projects/{id}  - 删除项目
"""

import pytest
from app.models.project import Project


class TestListProjects:
    """获取项目列表接口测试"""

    def test_list_projects_empty(self, client, auth_headers):
        """测试获取空项目列表"""
        response = client.get("/api/projects", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["items"] == []
        assert data["data"]["total"] == 0

    def test_list_projects_with_data(self, client, auth_headers, test_project):
        """测试获取包含项目的列表"""
        response = client.get("/api/projects", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]["items"]) == 1
        assert data["data"]["total"] == 1
        assert data["data"]["items"][0]["name"] == "Test Project"
        assert data["data"]["items"][0]["description"] == "A test project for unit testing"

    def test_list_projects_multiple(self, client, auth_headers, test_user, db_session):
        """测试获取多个项目"""
        # 创建多个项目
        for i in range(3):
            project = Project(
                name=f"Project {i}",
                description=f"Description {i}",
                user_id=test_user.id,
            )
            db_session.add(project)
        db_session.commit()

        response = client.get("/api/projects", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["total"] == 3
        assert len(data["data"]["items"]) == 3

    def test_list_projects_unauthenticated(self, client):
        """测试未认证用户获取项目列表"""
        response = client.get("/api/projects")
        assert response.status_code in (401, 403)

    def test_list_projects_pagination(self, client, auth_headers, test_user, db_session):
        """测试项目列表分页"""
        # 创建 5 个项目
        for i in range(5):
            project = Project(
                name=f"Paginated Project {i}",
                user_id=test_user.id,
            )
            db_session.add(project)
        db_session.commit()

        # 请求第一页，每页 2 条
        response = client.get(
            "/api/projects",
            headers=auth_headers,
            params={"skip": 0, "limit": 2},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 2

        # 请求第二页
        response = client.get(
            "/api/projects",
            headers=auth_headers,
            params={"skip": 2, "limit": 2},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 2

    def test_list_projects_only_own(self, client, auth_headers, second_user, db_session):
        """测试只能看到自己的项目"""
        # 为第二个用户创建项目
        other_project = Project(
            name="Other User Project",
            user_id=second_user.id,
        )
        db_session.add(other_project)
        db_session.commit()

        response = client.get("/api/projects", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        # 当前用户不应看到其他用户的项目
        assert data["data"]["total"] == 0


class TestGetProject:
    """获取项目详情接口测试"""

    def test_get_project_success(self, client, auth_headers, test_project):
        """测试获取存在的项目详情"""
        response = client.get(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == test_project.id
        assert data["data"]["name"] == "Test Project"
        assert data["data"]["description"] == "A test project for unit testing"
        assert data["data"]["user_id"] == test_project.user_id

    def test_get_project_not_found(self, client, auth_headers):
        """测试获取不存在的项目"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/api/projects/{fake_id}", headers=auth_headers)
        assert response.status_code == 404
        assert "Project not found" in response.json()["detail"]

    def test_get_project_unauthorized(self, client, auth_headers, test_project, second_user):
        """测试获取其他用户的项目应返回 403"""
        # 使用第二个用户的认证头访问第一个用户的项目
        token_response = client.post(
            "/api/auth/register",
            json={
                "username": second_user.username,
                "email": second_user.email,
                "password": "otherpass456",
            },
        )
        # 直接使用 second_user_auth_headers fixture 的 token
        from app.core.security import create_access_token
        token = create_access_token(data={"sub": second_user.id})
        headers = {"Authorization": f"Bearer {token}"}

        response = client.get(
            f"/api/projects/{test_project.id}",
            headers=headers,
        )
        assert response.status_code == 403
        assert "Not authorized" in response.json()["detail"]

    def test_get_project_unauthenticated(self, client, test_project):
        """测试未认证用户获取项目详情"""
        response = client.get(f"/api/projects/{test_project.id}")
        assert response.status_code in (401, 403)


class TestCreateProject:
    """创建项目接口测试"""

    def test_create_project_success(self, client, auth_headers):
        """测试正常创建项目"""
        response = client.post(
            "/api/projects",
            headers=auth_headers,
            json={
                "name": "New Project",
                "description": "A newly created project",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Project created successfully"
        assert data["data"]["name"] == "New Project"
        assert data["data"]["description"] == "A newly created project"
        assert "id" in data["data"]
        assert "created_at" in data["data"]

    def test_create_project_name_only(self, client, auth_headers):
        """测试仅提供名称创建项目"""
        response = client.post(
            "/api/projects",
            headers=auth_headers,
            json={"name": "Name Only Project"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Name Only Project"
        assert data["data"]["description"] is None

    def test_create_project_missing_name(self, client, auth_headers):
        """测试创建项目时缺少名称"""
        response = client.post(
            "/api/projects",
            headers=auth_headers,
            json={"description": "No name project"},
        )
        assert response.status_code == 422

    def test_create_project_unauthenticated(self, client):
        """测试未认证用户创建项目"""
        response = client.post(
            "/api/projects",
            json={"name": "Unauthorized Project"},
        )
        assert response.status_code in (401, 403)

    def test_create_project_empty_body(self, client, auth_headers):
        """测试创建项目时请求体为空"""
        response = client.post(
            "/api/projects",
            headers=auth_headers,
            json={},
        )
        assert response.status_code == 422


class TestUpdateProject:
    """更新项目接口测试"""

    def test_update_project_name(self, client, auth_headers, test_project):
        """测试更新项目名称"""
        response = client.put(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
            json={"name": "Updated Project Name"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Project updated successfully"
        assert data["data"]["name"] == "Updated Project Name"
        # 描述应保持不变
        assert data["data"]["description"] == test_project.description

    def test_update_project_description(self, client, auth_headers, test_project):
        """测试更新项目描述"""
        response = client.put(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
            json={"description": "Updated description"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["description"] == "Updated description"
        # 名称应保持不变
        assert data["data"]["name"] == test_project.name

    def test_update_project_both_fields(self, client, auth_headers, test_project):
        """测试同时更新名称和描述"""
        response = client.put(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
            json={
                "name": "Both Updated",
                "description": "Both fields updated",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "Both Updated"
        assert data["data"]["description"] == "Both fields updated"

    def test_update_project_not_found(self, client, auth_headers):
        """测试更新不存在的项目"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.put(
            f"/api/projects/{fake_id}",
            headers=auth_headers,
            json={"name": "Ghost Project"},
        )
        assert response.status_code == 403  # is_project_owner 返回 False

    def test_update_project_unauthorized(self, client, second_user_auth_headers, test_project):
        """测试更新其他用户的项目"""
        response = client.put(
            f"/api/projects/{test_project.id}",
            headers=second_user_auth_headers,
            json={"name": "Hacked Project"},
        )
        assert response.status_code == 403
        assert "Not authorized" in response.json()["detail"]

    def test_update_project_unauthenticated(self, client, test_project):
        """测试未认证用户更新项目"""
        response = client.put(
            f"/api/projects/{test_project.id}",
            json={"name": "Unauthorized Update"},
        )
        assert response.status_code in (401, 403)

    def test_update_project_no_changes(self, client, auth_headers, test_project):
        """测试不提供任何更新字段"""
        response = client.put(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
            json={},
        )
        # 应该成功返回，但字段不变
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == test_project.name


class TestDeleteProject:
    """删除项目接口测试"""

    def test_delete_project_success(self, client, auth_headers, test_project):
        """测试正常删除项目"""
        response = client.delete(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Project deleted successfully"

        # 验证项目已被删除
        get_response = client.get(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
        )
        assert get_response.status_code == 404

    def test_delete_project_not_found(self, client, auth_headers):
        """测试删除不存在的项目"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(
            f"/api/projects/{fake_id}",
            headers=auth_headers,
        )
        assert response.status_code == 403  # is_project_owner 返回 False

    def test_delete_project_unauthorized(self, client, second_user_auth_headers, test_project):
        """测试删除其他用户的项目"""
        response = client.delete(
            f"/api/projects/{test_project.id}",
            headers=second_user_auth_headers,
        )
        assert response.status_code == 403
        assert "Not authorized" in response.json()["detail"]

    def test_delete_project_unauthenticated(self, client, test_project):
        """测试未认证用户删除项目"""
        response = client.delete(f"/api/projects/{test_project.id}")
        assert response.status_code in (401, 403)

    def test_delete_project_twice(self, client, auth_headers, test_project):
        """测试重复删除同一项目"""
        # 第一次删除
        response = client.delete(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200

        # 第二次删除
        response = client.delete(
            f"/api/projects/{test_project.id}",
            headers=auth_headers,
        )
        assert response.status_code == 403  # 项目已不存在，is_project_owner 返回 False
