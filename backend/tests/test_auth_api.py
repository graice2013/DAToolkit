"""
认证 API 单元测试（Auth API Tests）

测试用户认证相关的 API 端点：
- POST /api/auth/register - 用户注册
- POST /api/auth/login    - 用户登录
- POST /api/auth/refresh  - 令牌刷新
- GET  /api/auth/me       - 获取当前用户信息
"""

import pytest


class TestRegister:
    """用户注册接口测试"""

    def test_register_success(self, client):
        """测试正常注册新用户"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "securepass123",
                "full_name": "New User",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "User created successfully"
        assert "user_id" in data["data"]
        assert isinstance(data["data"]["user_id"], str)

    def test_register_duplicate_username(self, client, test_user):
        """测试注册时用户名已存在"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "testuser",  # 已存在的用户名
                "email": "unique@example.com",
                "password": "securepass123",
            },
        )
        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]

    def test_register_duplicate_email(self, client, test_user):
        """测试注册时邮箱已存在"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "uniqueuser",
                "email": "test@example.com",  # 已存在的邮箱
                "password": "securepass123",
            },
        )
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_register_missing_fields(self, client):
        """测试注册时缺少必填字段"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "incomplete",
                # 缺少 email 和 password
            },
        )
        assert response.status_code == 422  # Pydantic 验证错误

    def test_register_invalid_email(self, client):
        """测试注册时邮箱格式不合法"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "bademail",
                "email": "not-an-email",
                "password": "securepass123",
            },
        )
        assert response.status_code == 422

    def test_register_without_full_name(self, client):
        """测试注册时不提供全名（可选字段）"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "nofullname",
                "email": "nofullname@example.com",
                "password": "securepass123",
            },
        )
        assert response.status_code == 200
        assert response.json()["success"] is True


class TestLogin:
    """用户登录接口测试"""

    def test_login_success(self, client, test_user, test_user_password):
        """测试正常登录"""
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": test_user_password,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]
        assert data["data"]["token_type"] == "bearer"
        assert data["data"]["user"]["username"] == "testuser"
        assert data["data"]["user"]["email"] == "test@example.com"

    def test_login_incorrect_password(self, client, test_user):
        """测试登录时密码错误"""
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """测试登录时用户不存在"""
        response = client.post(
            "/api/auth/login",
            json={
                "username": "nonexistent",
                "password": "anypassword",
            },
        )
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_missing_fields(self, client):
        """测试登录时缺少必填字段"""
        response = client.post(
            "/api/auth/login",
            json={"username": "testuser"},  # 缺少 password
        )
        assert response.status_code == 422

    def test_login_empty_body(self, client):
        """测试登录时请求体为空"""
        response = client.post("/api/auth/login", json={})
        assert response.status_code == 422


class TestRefresh:
    """令牌刷新接口测试"""

    def test_refresh_success(self, client, auth_tokens):
        """测试使用有效的刷新令牌获取新的访问令牌"""
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": auth_tokens["refresh_token"]},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        # 验证返回的是有效的 access_token（非空字符串）
        assert isinstance(data["data"]["access_token"], str)
        assert len(data["data"]["access_token"]) > 0

    def test_refresh_with_access_token(self, client, auth_tokens):
        """测试使用访问令牌（而非刷新令牌）尝试刷新"""
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": auth_tokens["access_token"]},
        )
        assert response.status_code == 401
        assert "Invalid refresh token" in response.json()["detail"]

    def test_refresh_with_invalid_token(self, client):
        """测试使用无效令牌尝试刷新"""
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": "invalid.token.here"},
        )
        assert response.status_code == 401

    def test_refresh_missing_token(self, client):
        """测试刷新时缺少令牌字段"""
        response = client.post("/api/auth/refresh", json={})
        assert response.status_code == 422


class TestGetMe:
    """获取当前用户信息接口测试"""

    def test_get_me_success(self, client, auth_headers, test_user):
        """测试已认证用户获取自己的信息"""
        response = client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["username"] == "testuser"
        assert data["data"]["email"] == "test@example.com"
        assert data["data"]["full_name"] == "Test User"
        assert data["data"]["role"] == "user"
        assert data["data"]["is_active"] is True

    def test_get_me_without_auth(self, client):
        """测试未认证用户获取信息应返回 401/403"""
        response = client.get("/api/auth/me")
        assert response.status_code in (401, 403)

    def test_get_me_with_invalid_token(self, client):
        """测试使用无效令牌获取信息"""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        assert response.status_code in (401, 403)

    def test_get_me_with_malformed_header(self, client):
        """测试使用格式错误的 Authorization 头"""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "NotBearer some_token"},
        )
        assert response.status_code in (401, 403)

    def test_get_me_no_bearer_prefix(self, client):
        """测试 Authorization 头缺少 Bearer 前缀"""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "sometoken"},
        )
        assert response.status_code in (401, 403)
