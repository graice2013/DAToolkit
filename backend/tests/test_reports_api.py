"""
报告 API 增强功能单元测试（Enhanced Reports API Tests）

测试报告增强功能相关的 API 端点：
- GET    /api/reports/templates        - 获取模板列表
- POST   /api/reports/generate         - 生成报告（增强版）
- GET    /api/reports                  - 获取报告列表
- GET    /api/reports/{id}/preview     - 预览报告
- GET    /api/reports/{id}/export      - 导出报告（支持 PDF）
- POST   /api/reports/{id}/share       - 创建分享链接
- GET    /api/reports/share/{token}    - 通过分享链接访问
"""

import pytest


class TestReportTemplates:
    """报告模板接口测试"""

    def test_list_templates_success(self, client, auth_headers):
        """测试获取模板列表"""
        response = client.get(
            "/api/reports/templates",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "templates" in data
        assert "total" in data
        assert data["total"] >= 1  # 至少有一个默认模板

    def test_list_templates_contains_default(self, client, auth_headers):
        """测试模板列表包含默认模板"""
        response = client.get(
            "/api/reports/templates",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        template_ids = [t["id"] for t in data["templates"]]
        assert "default" in template_ids

    def test_template_structure(self, client, auth_headers):
        """测试模板数据结构"""
        response = client.get(
            "/api/reports/templates",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        for template in data["templates"]:
            assert "id" in template
            assert "name" in template
            assert "description" in template
            assert "sections" in template
            assert "styles" in template


class TestGenerateEnhancedReport:
    """增强报告生成接口测试"""

    def test_generate_report_with_template(self, client, auth_headers, test_analysis):
        """测试使用模板生成报告"""
        response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={
                "analysis_id": test_analysis.id,
                "format": "html",
                "template_id": "default",
                "include_charts": True,
                "include_summary": True,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "id" in data["data"]
        assert data["data"]["template_id"] == "default"
        assert data["data"]["status"] == "completed"

    def test_generate_report_with_statistical_template(self, client, auth_headers, test_analysis):
        """测试使用统计分析模板生成报告"""
        response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={
                "analysis_id": test_analysis.id,
                "format": "html",
                "template_id": "statistical",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["template_id"] == "statistical"

    def test_generate_report_with_ml_template(self, client, auth_headers, test_analysis):
        """测试使用机器学习模板生成报告"""
        response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={
                "analysis_id": test_analysis.id,
                "format": "html",
                "template_id": "ml_report",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_generate_report_without_charts(self, client, auth_headers, test_analysis):
        """测试生成不含图表的报告"""
        response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={
                "analysis_id": test_analysis.id,
                "format": "html",
                "include_charts": False,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_generate_report_invalid_template(self, client, auth_headers, test_analysis):
        """测试使用无效模板 ID（应回退到默认模板）"""
        response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={
                "analysis_id": test_analysis.id,
                "format": "html",
                "template_id": "nonexistent_template",
            },
        )
        # 应该回退到默认模板，而不是报错
        assert response.status_code == 200


class TestReportList:
    """报告列表接口测试"""

    def test_list_reports_empty(self, client, auth_headers):
        """测试空报告列表"""
        response = client.get(
            "/api/reports",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "items" in data["data"]
        assert "total" in data["data"]

    def test_list_reports_with_data(self, client, auth_headers, test_analysis):
        """测试有数据的报告列表"""
        # 先创建一个报告
        client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )

        # 获取列表
        response = client.get(
            "/api/reports",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["total"] >= 1

    def test_list_reports_filter_by_analysis(self, client, auth_headers, test_analysis):
        """测试按分析任务筛选报告"""
        # 先创建一个报告
        client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )

        # 按分析任务筛选
        response = client.get(
            "/api/reports",
            headers=auth_headers,
            params={"analysis_id": test_analysis.id},
        )
        assert response.status_code == 200
        data = response.json()
        for item in data["data"]["items"]:
            assert item["analysis_id"] == test_analysis.id

    def test_list_reports_pagination(self, client, auth_headers, test_analysis):
        """测试报告列表分页"""
        # 创建多个报告
        for _ in range(3):
            client.post(
                "/api/reports/generate",
                headers=auth_headers,
                json={"analysis_id": test_analysis.id},
            )

        # 测试分页
        response = client.get(
            "/api/reports",
            headers=auth_headers,
            params={"skip": 0, "limit": 2},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) <= 2


class TestReportPreview:
    """报告预览接口测试"""

    def test_preview_report_success(self, client, auth_headers, test_analysis):
        """测试预览报告"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 预览报告
        response = client.get(
            f"/api/reports/{report_id}/preview",
            headers=auth_headers,
        )
        assert response.status_code == 200
        # 应该返回 HTML 内容
        assert "<!DOCTYPE html>" in response.text or "<html" in response.text

    def test_preview_report_not_found(self, client, auth_headers):
        """测试预览不存在的报告"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(
            f"/api/reports/{fake_id}/preview",
            headers=auth_headers,
        )
        assert response.status_code == 404


class TestReportExport:
    """报告导出接口测试"""

    def test_export_report_html(self, client, auth_headers, test_analysis):
        """测试导出 HTML 格式报告"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id, "format": "html"},
        )
        report_id = gen_response.json()["data"]["id"]

        # 导出 HTML
        response = client.get(
            f"/api/reports/{report_id}/export",
            headers=auth_headers,
            params={"format": "html"},
        )
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_export_report_csv(self, client, auth_headers, test_analysis):
        """测试导出 CSV 格式报告"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 导出 CSV
        response = client.get(
            f"/api/reports/{report_id}/export",
            headers=auth_headers,
            params={"format": "csv"},
        )
        assert response.status_code == 200
        assert "text/csv" in response.headers["content-type"]

    def test_export_report_xlsx(self, client, auth_headers, test_analysis):
        """测试导出 Excel 格式报告"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 导出 Excel
        response = client.get(
            f"/api/reports/{report_id}/export",
            headers=auth_headers,
            params={"format": "xlsx"},
        )
        assert response.status_code == 200
        assert "spreadsheetml" in response.headers["content-type"]

    def test_export_report_not_found(self, client, auth_headers):
        """测试导出不存在的报告"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(
            f"/api/reports/{fake_id}/export",
            headers=auth_headers,
        )
        assert response.status_code == 404


class TestReportShare:
    """报告分享接口测试"""

    def test_share_report_success(self, client, auth_headers, test_analysis):
        """测试创建分享链接"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 创建分享链接
        response = client.post(
            f"/api/reports/{report_id}/share",
            headers=auth_headers,
            json={"expires_hours": 24},
        )
        assert response.status_code == 200
        data = response.json()
        assert "share_url" in data
        assert "share_token" in data
        assert "expires_at" in data

    def test_share_report_custom_expiry(self, client, auth_headers, test_analysis):
        """测试自定义过期时间"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 创建分享链接（48小时）
        response = client.post(
            f"/api/reports/{report_id}/share",
            headers=auth_headers,
            json={"expires_hours": 48},
        )
        assert response.status_code == 200

    def test_access_shared_report(self, client, auth_headers, test_analysis):
        """测试通过分享链接访问报告"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 创建分享链接
        share_response = client.post(
            f"/api/reports/{report_id}/share",
            headers=auth_headers,
            json={"expires_hours": 24},
        )
        share_token = share_response.json()["share_token"]

        # 通过分享链接访问（无需认证）
        response = client.get(f"/api/reports/share/{share_token}")
        assert response.status_code == 200
        assert "<!DOCTYPE html>" in response.text or "<html" in response.text

    def test_access_invalid_share_token(self, client):
        """测试访问无效的分享令牌"""
        fake_token = "invalid_token_12345"
        response = client.get(f"/api/reports/share/{fake_token}")
        assert response.status_code == 404

    def test_share_report_not_found(self, client, auth_headers):
        """测试分享不存在的报告"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.post(
            f"/api/reports/{fake_id}/share",
            headers=auth_headers,
            json={"expires_hours": 24},
        )
        assert response.status_code == 404


class TestReportDetail:
    """报告详情接口测试（增强版）"""

    def test_get_report_with_html_content(self, client, auth_headers, test_analysis):
        """测试获取报告详情包含 HTML 内容"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 获取详情
        response = client.get(
            f"/api/reports/{report_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "html_content" in data["data"]
        assert "summary" in data["data"]
        assert "charts" in data["data"]

    def test_get_report_with_template_info(self, client, auth_headers, test_analysis):
        """测试获取报告详情包含模板信息"""
        # 使用特定模板创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={
                "analysis_id": test_analysis.id,
                "template_id": "statistical",
            },
        )
        report_id = gen_response.json()["data"]["id"]

        # 获取详情
        response = client.get(
            f"/api/reports/{report_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["template_id"] == "statistical"


class TestReportDelete:
    """报告删除接口测试"""

    def test_delete_report_success(self, client, auth_headers, test_analysis):
        """测试删除报告"""
        # 先创建报告
        gen_response = client.post(
            "/api/reports/generate",
            headers=auth_headers,
            json={"analysis_id": test_analysis.id},
        )
        report_id = gen_response.json()["data"]["id"]

        # 删除报告
        response = client.delete(
            f"/api/reports/{report_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200

        # 验证已删除
        get_response = client.get(
            f"/api/reports/{report_id}",
            headers=auth_headers,
        )
        assert get_response.status_code == 404
