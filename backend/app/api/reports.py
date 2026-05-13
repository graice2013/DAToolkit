"""
报告 API（Reports API）

本模块提供报告生成、查询、导出和删除的 REST 接口。
所有接口均以 /reports 为路由前缀，且需要用户认证。

接口列表：
- GET    /reports/templates        - 获取报告模板列表
- POST   /reports/generate         - 从分析结果生成报告
- GET    /reports                  - 获取报告列表
- GET    /reports/{report_id}      - 获取报告详情
- GET    /reports/{report_id}/preview - 预览报告（HTML）
- GET    /reports/{report_id}/export - 导出报告（CSV/XLSX/PDF/HTML）
- POST   /reports/{report_id}/share - 创建分享链接
- GET    /reports/share/{token}    - 通过分享令牌获取报告
- DELETE /reports/{report_id}      - 删除报告
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response, HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.common import SuccessResponse
from app.schemas.report import (
    ReportRequest,
    ReportDetailResponse,
    ReportTemplateListResponse,
    ShareReportRequest,
    ShareReportResponse,
)
from app.services.report_service import ReportService
from app.services.report_template_service import ReportTemplateService
from app.models.report import Report
from app.models.analysis import Analysis
from app.models.user import User
from app.api.deps import get_current_user
from datetime import datetime
from typing import Optional


# 创建报告路由器，所有路由以 /reports 为前缀，标签为 "Reports"
router = APIRouter(prefix="/reports", tags=["Reports"])


# ==================== 模板相关接口 ====================

@router.get("/templates", response_model=ReportTemplateListResponse)
def list_templates():
    """
    获取报告模板列表

    HTTP 方法: GET
    路径: /reports/templates
    返回值:
        - ReportTemplateListResponse 包含模板列表
    """
    templates = ReportTemplateService.get_all_templates()
    return ReportTemplateListResponse(templates=templates, total=len(templates))


# ==================== 报告生成接口 ====================

@router.post("/generate", response_model=SuccessResponse)
def generate_report(
        request: ReportRequest,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    从分析结果生成报告

    HTTP 方法: POST
    路径: /reports/generate
    请求体参数（ReportRequest）:
        - analysis_id: str - 关联的分析任务 ID（必填）
        - format: str - 导出格式，默认 "html"
        - template_id: str - 模板 ID，默认 "default"
        - include_charts: bool - 是否包含图表
        - include_summary: bool - 是否包含摘要
    返回值:
        - SuccessResponse 包含 data（报告详情）
    异常:
        - 404: 分析任务不存在
        - 400: 不支持的格式
    """
    # 根据 analysis_id 查找分析任务
    analysis = db.query(Analysis).filter(Analysis.id == request.analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    # 获取模板
    template = ReportTemplateService.get_template_by_id(request.template_id)
    if not template:
        template = ReportTemplateService.get_default_template()

    # 增强报告内容
    analysis_result = analysis.result or {}
    enhanced_data = ReportService.enhance_report_content(
        analysis.analysis_type,
        analysis_result,
        analysis.name,
    )

    # 应用模板生成报告内容结构
    report_content = ReportTemplateService.apply_template(
        template,
        enhanced_data,
        analysis.name,
        analysis.analysis_type,
    )

    # 生成 HTML 内容
    html_content = ReportTemplateService.generate_html_content(
        template,
        report_content,
        f"Report for {analysis.name}",
    )

    # 提取图表数据
    charts = enhanced_data.get("charts", []) if request.include_charts else []

    # 创建 Report 记录
    report = Report(
        analysis_id=request.analysis_id,
        name=f"Report for {analysis.name}",
        template_id=request.template_id,
        format=request.format,
        content=report_content,
        html_content=html_content,
        summary=enhanced_data.get("conclusion", ""),
        charts=charts,
        status="completed",
        completed_at=datetime.utcnow()
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return SuccessResponse(
        message="Report generated successfully",
        data={
            "id": report.id,
            "analysis_id": report.analysis_id,
            "name": report.name,
            "template_id": report.template_id,
            "format": report.format,
            "status": report.status,
            "summary": report.summary,
            "created_at": report.created_at.isoformat() if report.created_at else None,
            "completed_at": report.completed_at.isoformat() if report.completed_at else None,
        }
    )


# ==================== 报告列表接口 ====================

@router.get("", response_model=SuccessResponse)
def list_reports(
        analysis_id: Optional[str] = Query(None, description="按分析任务 ID 筛选"),
        skip: int = Query(0, ge=0),
        limit: int = Query(20, ge=1, le=100),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取报告列表

    HTTP 方法: GET
    路径: /reports
    查询参数:
        - analysis_id: str - 按分析任务 ID 筛选（可选）
        - skip: int - 分页偏移量
        - limit: int - 每页数量
    返回值:
        - SuccessResponse 包含 data（items: 报告列表, total: 总数）
    """
    query = db.query(Report)

    if analysis_id:
        query = query.filter(Report.analysis_id == analysis_id)

    total = query.count()
    reports = query.order_by(Report.created_at.desc()).offset(skip).limit(limit).all()

    return SuccessResponse(
        data={
            "items": [
                {
                    "id": r.id,
                    "analysis_id": r.analysis_id,
                    "name": r.name,
                    "template_id": r.template_id,
                    "format": r.format,
                    "status": r.status,
                    "summary": r.summary[:100] + "..." if r.summary and len(r.summary) > 100 else r.summary,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in reports
            ],
            "total": total,
        }
    )


# ==================== 报告详情接口 ====================

@router.get("/{report_id}", response_model=SuccessResponse)
def get_report(
        report_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取报告详情

    HTTP 方法: GET
    路径: /reports/{report_id}
    路径参数:
        - report_id: str - 报告 ID
    返回值:
        - SuccessResponse 包含 data（报告详情）
    异常:
        - 404: 报告不存在
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return SuccessResponse(
        data={
            "id": report.id,
            "analysis_id": report.analysis_id,
            "name": report.name,
            "template_id": report.template_id,
            "format": report.format,
            "content": report.content,
            "html_content": report.html_content,
            "summary": report.summary,
            "charts": report.charts,
            "share_token": report.share_token,
            "share_expires_at": report.share_expires_at.isoformat() if report.share_expires_at else None,
            "status": report.status,
            "created_at": report.created_at.isoformat() if report.created_at else None,
            "completed_at": report.completed_at.isoformat() if report.completed_at else None,
        }
    )


# ==================== 报告预览接口 ====================

@router.get("/{report_id}/preview", response_class=HTMLResponse)
def preview_report(
        report_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    预览报告（HTML 格式）

    HTTP 方法: GET
    路径: /reports/{report_id}/preview
    路径参数:
        - report_id: str - 报告 ID
    返回值:
        - HTML 内容
    异常:
        - 404: 报告不存在
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.html_content:
        return HTMLResponse(content=report.html_content)
    else:
        # 如果没有 HTML 内容，生成一个简单的预览
        return HTMLResponse(content=f"<html><body><h1>{report.name}</h1><p>报告内容暂不可用</p></body></html>")


# ==================== 报告导出接口 ====================

@router.get("/{report_id}/export")
def export_report(
        report_id: str,
        format: str = Query(default="pdf", description="导出格式（csv/xlsx/pdf/html）"),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    导出报告文件

    HTTP 方法: GET
    路径: /reports/{report_id}/export
    路径参数:
        - report_id: str - 报告 ID
    查询参数:
        - format: str - 导出格式，默认 "pdf"
    返回值:
        - 文件流，Content-Type 根据格式自动设置
    异常:
        - 404: 报告不存在
        - 400: 导出格式不支持
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    try:
        if format == "html":
            if report.html_content:
                content = report.html_content
            else:
                content = f"<html><body><h1>{report.name}</h1><p>报告内容暂不可用</p></body></html>"
            return Response(
                content=content.encode("utf-8"),
                media_type="text/html",
                headers={"Content-Disposition": f'attachment; filename="{report.name}.html"'}
            )

        elif format == "pdf":
            if not report.html_content:
                raise HTTPException(status_code=400, detail="No HTML content available for PDF generation")

            try:
                content, filename, media_type = ReportService.generate_pdf_report(
                    report.html_content, filename=f"{report.name}.pdf"
                )
                return Response(
                    content=content,
                    media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'}
                )
            except ImportError:
                # PDF 库不可用，返回 HTML 作为替代
                raise HTTPException(
                    status_code=400,
                    detail="PDF generation is not available. Please use HTML format or install weasyprint/reportlab."
                )

        elif format in ["csv", "xlsx"]:
            # 从报告内容提取数据
            raw_data = report.content or {}
            if isinstance(raw_data, dict):
                sections = raw_data.get("sections", {})
                # 尝试从统计部分提取数据
                stats = sections.get("statistics", {}).get("data", {})
                if stats:
                    export_data = [{"key": k, "value": v} for k, v in stats.items()]
                else:
                    export_data = [{"key": k, "value": str(v)} for k, v in raw_data.items()]
            else:
                export_data = raw_data if isinstance(raw_data, list) else []

            if not export_data:
                raise HTTPException(status_code=400, detail="No data available for export")

            if format == "csv":
                content, filename, media_type = ReportService.generate_csv_report(
                    export_data, filename=f"{report.name}.csv"
                )
                return Response(
                    content=content.encode("utf-8"),
                    media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'}
                )
            else:
                content, filename, media_type = ReportService.generate_excel_report(
                    export_data, filename=f"{report.name}.xlsx"
                )
                return Response(
                    content=content,
                    media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'}
                )

        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==================== 分享接口 ====================

@router.post("/{report_id}/share", response_model=ShareReportResponse)
def share_report(
        report_id: str,
        request: ShareReportRequest = ShareReportRequest(),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建报告分享链接

    HTTP 方法: POST
    路径: /reports/{report_id}/share
    路径参数:
        - report_id: str - 报告 ID
    请求体参数:
        - expires_hours: int - 有效期（小时），默认 24
    返回值:
        - ShareReportResponse 包含分享链接和过期时间
    异常:
        - 404: 报告不存在
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    # 设置分享令牌
    report.set_share_token(expires_hours=request.expires_hours)
    db.commit()
    db.refresh(report)

    # 生成分享 URL
    share_url = f"/api/reports/share/{report.share_token}"

    return ShareReportResponse(
        share_url=share_url,
        share_token=report.share_token,
        expires_at=report.share_expires_at
    )


@router.get("/share/{token}", response_class=HTMLResponse)
def get_shared_report(
        token: str,
        db: Session = Depends(get_db)
):
    """
    通过分享令牌获取报告（公开访问，无需认证）

    HTTP 方法: GET
    路径: /reports/share/{token}
    路径参数:
        - token: str - 分享令牌
    返回值:
        - HTML 内容
    异常:
        - 404: 分享链接不存在或已过期
    """
    report = db.query(Report).filter(Report.share_token == token).first()
    if not report:
        raise HTTPException(status_code=404, detail="Share link not found")

    if not report.is_share_valid():
        raise HTTPException(status_code=410, detail="Share link has expired")

    if report.html_content:
        return HTMLResponse(content=report.html_content)
    else:
        return HTMLResponse(content=f"<html><body><h1>{report.name}</h1><p>报告内容暂不可用</p></body></html>")


# ==================== 删除接口 ====================

@router.delete("/{report_id}", response_model=SuccessResponse)
def delete_report(
        report_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    删除报告

    HTTP 方法: DELETE
    路径: /reports/{report_id}
    路径参数:
        - report_id: str - 报告 ID
    返回值:
        - SuccessResponse 包含 message
    异常:
        - 404: 报告不存在
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    db.delete(report)
    db.commit()

    return SuccessResponse(message="Report deleted successfully")
