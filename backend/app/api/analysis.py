"""
数据分析 API（Analysis API）

本模块提供数据分析任务的 REST 接口，支持分析任务的创建、执行、结果查询和图表导出。
分析任务支持后台异步执行，通过 FastAPI 的 BackgroundTasks 机制实现。
所有接口均以 /analysis 为路由前缀，且需要用户认证。

接口列表：
- GET    /analysis                  - 获取指定项目下的分析任务列表
- GET    /analysis/{id}             - 获取指定分析任务详情
- POST   /analysis                  - 创建并执行新的分析任务
- PUT    /analysis/{id}             - 更新指定分析任务
- DELETE /analysis/{id}             - 删除指定分析任务
- POST   /analysis/{id}/execute     - 重新执行指定分析任务
- GET    /analysis/{id}/chart       - 导出分析结果为学术风格图表（支持 PNG/SVG/PDF）
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.analysis import AnalysisCreate, AnalysisUpdate, AnalysisResponse
from app.schemas.common import SuccessResponse
from app.services.analysis_service import AnalysisService
from app.services.dataset_service import DatasetService
from app.services.project_service import ProjectService
from app.models.user import User
from app.api.deps import get_current_user
from app.visualization.chart_generator import ChartGenerator
import pandas as pd
import os

# 创建分析路由器，所有路由以 /analysis 为前缀，标签为 "Analysis"
router = APIRouter(prefix="/analysis", tags=["Analysis"])


def run_analysis_background(db: Session, analysis_id: str, dataset_file_path: str):
    """
    后台分析执行任务

    该函数在后台线程中运行，负责：
    1. 根据文件扩展名加载对应格式的数据文件（CSV/TSV/Excel）
    2. 调用 AnalysisService 执行分析逻辑
    3. 如果执行失败，将分析任务状态更新为 "failed" 并记录错误信息

    参数:
        db: Session              - 数据库会话
        analysis_id: str         - 分析任务ID
        dataset_file_path: str   - 数据集文件路径
    """
    try:
        # 根据文件扩展名选择对应的读取方式
        if dataset_file_path.endswith(".csv") or dataset_file_path.endswith(".tsv"):
            df = pd.read_csv(dataset_file_path)
        elif dataset_file_path.endswith(".xlsx") or dataset_file_path.endswith(".xls"):
            df = pd.read_excel(dataset_file_path)
        else:
            df = pd.DataFrame()

        # 执行分析逻辑
        AnalysisService.execute_analysis(db, analysis_id, df)
    except Exception as e:
        # 执行失败时更新分析任务状态为失败
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if analysis:
            analysis.status = "failed"
            analysis.error_message = str(e)
            db.commit()


@router.get("", response_model=SuccessResponse)
def list_analyses(
        project_id: str,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取指定项目下的分析任务列表

    HTTP 方法: GET
    路径: /analysis
    查询参数:
        - project_id: str - 项目ID（必填）
        - skip: int      - 分页偏移量，默认 0
        - limit: int     - 每页最大数量，默认 100
    返回值:
        - SuccessResponse 包含 data（items: 分析任务列表, total: 总数）
    异常:
        - 403: 无权访问该项目
    依赖:
        - 需要有效的访问令牌
    """
    # 验证当前用户是否为项目所有者
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    # 查询该项目下的所有分析任务
    analyses = AnalysisService.get_analyses_by_project(db, project_id, skip, limit)
    return SuccessResponse(
        data={
            "items": [AnalysisResponse.model_validate(a).model_dump() for a in analyses],
            "total": len(analyses)
        }
    )


@router.get("/{analysis_id}", response_model=SuccessResponse)
def get_analysis(
        analysis_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取指定分析任务详情

    HTTP 方法: GET
    路径: /analysis/{analysis_id}
    路径参数:
        - analysis_id: str - 分析任务ID
    返回值:
        - SuccessResponse 包含 data（分析任务详情 AnalysisResponse）
    异常:
        - 404: 分析任务不存在
        - 403: 无权访问该分析任务
    依赖:
        - 需要有效的访问令牌
    """
    # 根据ID查询分析任务
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    # 通过关联项目验证权限
    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=AnalysisResponse.model_validate(analysis).model_dump())


@router.post("", response_model=SuccessResponse)
def create_analysis(
        analysis_data: AnalysisCreate,
        background_tasks: BackgroundTasks,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建并执行新的分析任务

    HTTP 方法: POST
    路径: /analysis
    请求体参数（AnalysisCreate）:
        - project_id: str    - 所属项目ID（必填）
        - dataset_id: str    - 关联数据集ID（可选）
        - analysis_type: str - 分析类型（必填）
        - config: dict       - 分析配置参数（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（分析任务详情）
    异常:
        - 403: 无权在该项目下创建分析任务
        - 404: 关联的数据集不存在
    说明:
        - 如果关联了数据集且文件存在，将自动在后台启动分析执行
    依赖:
        - 需要有效的访问令牌
    """
    # 验证当前用户是否为项目所有者
    if not ProjectService.is_project_owner(db, analysis_data.project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    # 获取关联数据集的文件路径
    dataset_file_path = None
    if analysis_data.dataset_id:
        dataset = DatasetService.get_dataset_by_id(db, analysis_data.dataset_id)
        if not dataset:
            raise HTTPException(status_code=404, detail="Dataset not found")
        dataset_file_path = dataset.file_path

    # 创建分析任务记录
    analysis = AnalysisService.create_analysis(db, analysis_data)

    # 如果数据集文件存在，将分析任务添加到后台执行队列
    if dataset_file_path and os.path.exists(dataset_file_path):
        background_tasks.add_task(run_analysis_background, db, analysis.id, dataset_file_path)

    return SuccessResponse(
        message="Analysis created successfully",
        data=AnalysisResponse.model_validate(analysis).model_dump()
    )


@router.put("/{analysis_id}", response_model=SuccessResponse)
def update_analysis(
        analysis_id: str,
        analysis_data: AnalysisUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    更新指定分析任务

    HTTP 方法: PUT
    路径: /analysis/{analysis_id}
    路径参数:
        - analysis_id: str - 分析任务ID
    请求体参数（AnalysisUpdate）:
        - analysis_type: str - 分析类型（可选）
        - config: dict       - 分析配置参数（可选）
        - status: str        - 任务状态（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（更新后的分析任务详情）
    异常:
        - 404: 分析任务不存在
        - 403: 无权修改该分析任务
    依赖:
        - 需要有效的访问令牌
    """
    # 查询分析任务并验证权限
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 执行更新操作
    updated = AnalysisService.update_analysis(db, analysis_id, analysis_data)
    return SuccessResponse(
        message="Analysis updated successfully",
        data=AnalysisResponse.model_validate(updated).model_dump()
    )


@router.delete("/{analysis_id}", response_model=SuccessResponse)
def delete_analysis(
        analysis_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    删除指定分析任务

    HTTP 方法: DELETE
    路径: /analysis/{analysis_id}
    路径参数:
        - analysis_id: str - 分析任务ID
    返回值:
        - SuccessResponse 包含 message
    异常:
        - 404: 分析任务不存在
        - 403: 无权删除该分析任务
    依赖:
        - 需要有效的访问令牌
    """
    # 查询分析任务并验证权限
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 执行删除操作
    AnalysisService.delete_analysis(db, analysis_id)
    return SuccessResponse(message="Analysis deleted successfully")


@router.post("/{analysis_id}/execute", response_model=SuccessResponse)
def execute_analysis(
        analysis_id: str,
        background_tasks: BackgroundTasks,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    重新执行指定分析任务

    HTTP 方法: POST
    路径: /analysis/{analysis_id}/execute
    路径参数:
        - analysis_id: str - 分析任务ID
    返回值:
        - SuccessResponse 包含 message 和 data（分析任务详情，状态为 running）
    异常:
        - 404: 分析任务或数据集文件不存在
        - 403: 无权执行该分析任务
        - 400: 该分析任务未关联数据集
    说明:
        - 将分析任务状态重置为 "running"，进度重置为 0
        - 分析逻辑在后台异步执行
    依赖:
        - 需要有效的访问令牌
    """
    # 查询分析任务并验证权限
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 检查分析任务是否关联了数据集
    if not analysis.dataset_id:
        raise HTTPException(status_code=400, detail="No dataset associated with this analysis")

    # 检查数据集文件是否存在
    dataset = DatasetService.get_dataset_by_id(db, analysis.dataset_id)
    if not dataset or not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 重置分析任务状态为运行中
    analysis.status = "running"
    analysis.progress = 0
    db.commit()

    # 将分析任务添加到后台执行队列
    background_tasks.add_task(run_analysis_background, db, analysis.id, dataset.file_path)

    return SuccessResponse(
        message="Analysis execution started",
        data=AnalysisResponse.model_validate(analysis).model_dump()
    )


@router.get("/{analysis_id}/chart")
def export_analysis_chart(
        analysis_id: str,
        format: str = Query("png", description="Output format: png, svg, pdf"),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    导出分析结果为学术风格图表

    HTTP 方法: GET
    路径: /analysis/{analysis_id}/chart
    路径参数:
        - analysis_id: str - 分析任务ID
    查询参数:
        - format: str - 输出格式，支持 png/svg/pdf，默认 png
    返回值:
        - Response: 图像文件二进制数据（对应的 MIME 类型）
            - png: image/png
            - svg: image/svg+xml
            - pdf: application/pdf
        - 响应头 Content-Disposition 包含文件名
    异常:
        - 404: 分析任务不存在
        - 403: 无权访问该分析任务
        - 400: 分析任务未完成或无分析结果，或不支持的输出格式
        - 500: 图表生成失败
    说明:
        - 使用 Nature 风格配色方案生成学术风格图表
        - 仅在分析任务状态为 "completed" 时可导出
    依赖:
        - 需要有效的访问令牌
    """
    # 查询分析任务并验证权限
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    project = ProjectService.get_project_by_id(db, analysis.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 检查分析任务是否已完成
    if analysis.status != "completed":
        raise HTTPException(status_code=400, detail="Analysis has not completed yet")

    # 检查是否有分析结果
    if not analysis.result:
        raise HTTPException(status_code=400, detail="No analysis result available")

    # 验证并规范化输出格式
    format = format.lower().strip()
    if format not in ("png", "svg", "pdf"):
        raise HTTPException(status_code=400, detail="Unsupported format. Use png, svg, or pdf.")

    # 调用图表生成器生成图表
    image_bytes = ChartGenerator.generate_chart(
        analysis_type=analysis.analysis_type,
        result=analysis.result,
        output_format=format,
    )

    if not image_bytes:
        raise HTTPException(status_code=500, detail="Failed to generate chart for this analysis type")

    # 定义各格式对应的 MIME 类型
    mime_types = {
        "png": "image/png",
        "svg": "image/svg+xml",
        "pdf": "application/pdf",
    }

    # 生成下载文件名
    filename = f"analysis_{analysis_id[:8]}_{analysis.analysis_type}.{format}"

    # 返回图像二进制响应
    return Response(
        content=image_bytes,
        media_type=mime_types[format],
        headers={
            "Content-Disposition": f'inline; filename="{filename}"'
        }
    )
