"""
报告管理 API 模块 (v1)

提供报告生成、查询、导出和分享的 REST 接口：
- 获取报告模板列表
- 生成报告
- 获取报告列表
- 获取报告详情
- 预览报告
- 导出报告
- 创建分享链接
- 删除报告
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response, HTMLResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.schemas.common import SuccessResponse
from app.schemas.report import (
    ReportRequest,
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

router = APIRouter()


@router.get("/templates", response_model=ReportTemplateListResponse, summary="获取报告模板")
def list_templates():
    """获取所有可用的报告模板列表"""
    templates = ReportTemplateService.get_all_templates()
    return ReportTemplateListResponse(templates=templates, total=len(templates))


@router.post("/generate", response_model=SuccessResponse, summary="生成报告")
def generate_report(
    request: ReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    从分析结果生成报告
    
    - **analysis_id**: 关联的分析任务 ID（必填）
    - **format**: 导出格式，默认 "html"
    - **template_id**: 模板 ID，默认 "default"
    - **include_charts**: 是否包含图表
    - **include_summary**: 是否包含摘要
    """
    analysis = db.query(Analysis).filter(Analysis.id == request.analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    template = ReportTemplateService.get_template_by_id(request.template_id)
    if not template:
        template = ReportTemplateService.get_default_template()

    analysis_result = analysis.result or {}
    enhanced_data = ReportService.enhance_report_content(
        analysis.analysis_type,
        analysis_result,
        analysis.name,
    )

    report_content = ReportTemplateService.apply_template(
        template,
        enhanced_data,
        analysis.name,
        analysis.analysis_type,
    )

    html_content = ReportTemplateService.generate_html_content(
        template,
        report_content,
        f"Report for {analysis.name}",
    )

    charts = enhanced_data.get("charts", []) if request.include_charts else []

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


@router.get("", response_model=SuccessResponse, summary="获取报告列表")
def list_reports(
    analysis_id: Optional[str] = Query(None, description="按分析任务 ID 筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取报告列表
    
    - **analysis_id**: 按分析任务 ID 筛选（可选）
    - **skip**: 分页偏移量
    - **limit**: 每页数量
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


@router.get("/{report_id}", response_model=SuccessResponse, summary="获取报告详情")
def get_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取报告详情
    
    - **report_id**: 报告 ID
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


@router.get("/{report_id}/preview", response_class=HTMLResponse, summary="预览报告")
def preview_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    预览报告（HTML 格式）
    
    - **report_id**: 报告 ID
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.html_content:
        return HTMLResponse(content=report.html_content)
    else:
        return HTMLResponse(content=f"<html><body><h1>{report.name}</h1><p>报告内容暂不可用</p></body></html>")


@router.get("/{report_id}/export", summary="导出报告")
def export_report(
    report_id: str,
    format: str = Query(default="pdf", description="导出格式（csv/xlsx/pdf/html）"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    导出报告文件
    
    - **report_id**: 报告 ID
    - **format**: 导出格式，默认 "pdf"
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
                raise HTTPException(
                    status_code=400,
                    detail="PDF generation is not available. Please use HTML format or install weasyprint/reportlab."
                )

        elif format in ["csv", "xlsx"]:
            raw_data = report.content or {}
            if isinstance(raw_data, dict):
                sections = raw_data.get("sections", {})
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


@router.post("/{report_id}/share", response_model=ShareReportResponse, summary="分享报告")
def share_report(
    report_id: str,
    request: ShareReportRequest = ShareReportRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建报告分享链接
    
    - **report_id**: 报告 ID
    - **expires_hours**: 有效期（小时），默认 24
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    report.set_share_token(expires_hours=request.expires_hours)
    db.commit()
    db.refresh(report)

    share_url = f"/api/v1/reports/share/{report.share_token}"

    return ShareReportResponse(
        share_url=share_url,
        share_token=report.share_token,
        expires_at=report.share_expires_at
    )


@router.get("/share/{token}", response_class=HTMLResponse, summary="访问分享报告")
def get_shared_report(token: str, db: Session = Depends(get_db)):
    """
    通过分享令牌获取报告（公开访问，无需认证）
    
    - **token**: 分享令牌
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


@router.delete("/{report_id}", response_model=SuccessResponse, summary="删除报告")
def delete_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除报告
    
    - **report_id**: 报告 ID
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    db.delete(report)
    db.commit()

    return SuccessResponse(message="Report deleted successfully")
