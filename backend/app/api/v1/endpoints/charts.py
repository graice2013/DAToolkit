"""
图表生成 API 模块 (v1)

提供通用图表生成的 REST 接口：
- 生成图表
- 获取支持的图表类型
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Any, Dict

from app.schemas.common import SuccessResponse
from app.visualization.chart_generator import ChartGenerator
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()


class ChartRequest(BaseModel):
    """图表生成请求"""
    chart_type: str  # pie, bar, grouped_bar, stacked_bar, dual_axis, quadrant
    data: Dict[str, Any]
    format: str = "png"


SUPPORTED_CHART_TYPES = ["pie", "bar", "grouped_bar", "stacked_bar", "dual_axis", "quadrant"]


@router.post("/generate", summary="生成图表")
def generate_chart(
    req: ChartRequest,
    current_user: User = Depends(get_current_user),
):
    """
    生成通用图表
    
    支持的图表类型: pie, bar, grouped_bar, stacked_bar, dual_axis, quadrant
    
    - **chart_type**: 图表类型
    - **data**: 图表数据
    - **format**: 输出格式，默认 png
    """
    if req.chart_type not in SUPPORTED_CHART_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported chart type: {req.chart_type}. Supported: {', '.join(SUPPORTED_CHART_TYPES)}"
        )

    fmt = req.format.lower().strip()
    if fmt not in ("png", "svg", "pdf"):
        raise HTTPException(status_code=400, detail="Unsupported format. Use png, svg, or pdf.")

    image_bytes = ChartGenerator.generate_general_chart(
        chart_type=req.chart_type,
        data=req.data,
        output_format=fmt,
    )

    if not image_bytes:
        raise HTTPException(status_code=500, detail="Failed to generate chart. Check your data structure.")

    from fastapi.responses import Response
    mime_types = {"png": "image/png", "svg": "image/svg+xml", "pdf": "application/pdf"}
    filename = f"chart_{req.chart_type}.{fmt}"

    return Response(
        content=image_bytes,
        media_type=mime_types[fmt],
        headers={"Content-Disposition": f'inline; filename="{filename}"'}
    )


@router.get("/types", summary="获取图表类型")
def list_chart_types():
    """获取所有支持的图表类型及其数据结构说明"""
    return {
        "types": {
            "pie": {
                "description": "饼图 / 环形图",
                "required_fields": ["labels", "values"],
                "optional_fields": ["title", "donut", "show_percentage", "show_legend"],
                "example": {
                    "labels": ["A", "B", "C"],
                    "values": [30, 50, 20],
                    "title": "Sales by Region",
                    "donut": True
                }
            },
            "bar": {
                "description": "柱状图（垂直或水平）",
                "required_fields": ["categories", "values"],
                "optional_fields": ["title", "xlabel", "ylabel", "horizontal", "show_values", "color"],
                "example": {
                    "categories": ["Q1", "Q2", "Q3", "Q4"],
                    "values": [100, 200, 150, 250],
                    "title": "Quarterly Revenue"
                }
            },
            "grouped_bar": {
                "description": "分组柱状图（多系列）",
                "required_fields": ["categories", "series"],
                "optional_fields": ["title", "xlabel", "ylabel", "show_legend", "show_values"],
                "example": {
                    "categories": ["Q1", "Q2", "Q3", "Q4"],
                    "series": [
                        {"name": "2023", "values": [100, 200, 150, 250]},
                        {"name": "2024", "values": [120, 220, 180, 280]}
                    ]
                }
            },
            "stacked_bar": {
                "description": "堆叠柱状图",
                "required_fields": ["categories", "series"],
                "optional_fields": ["title", "xlabel", "ylabel", "show_legend", "show_total", "horizontal"],
                "example": {
                    "categories": ["Q1", "Q2", "Q3", "Q4"],
                    "series": [
                        {"name": "Product A", "values": [50, 80, 60, 90]},
                        {"name": "Product B", "values": [30, 50, 40, 70]},
                        {"name": "Product C", "values": [20, 70, 50, 90]}
                    ]
                }
            },
            "dual_axis": {
                "description": "双 Y 轴图表（柱状+折线）",
                "required_fields": ["categories", "bar_values", "line_values"],
                "optional_fields": ["title", "xlabel", "bar_label", "line_label", "bar_color", "line_color"],
                "example": {
                    "categories": ["Jan", "Feb", "Mar", "Apr", "May"],
                    "bar_values": [10000, 12000, 11000, 15000, 14000],
                    "line_values": [4.2, 4.5, 4.1, 4.8, 4.6],
                    "bar_label": "Revenue ($)",
                    "line_label": "Satisfaction"
                }
            },
            "quadrant": {
                "description": "四象限散点图",
                "required_fields": ["points"],
                "optional_fields": ["title", "xlabel", "ylabel", "x_threshold", "y_threshold", "quadrant_labels"],
                "example": {
                    "points": [
                        {"x": 2, "y": 8, "label": "Star", "size": 120},
                        {"x": 7, "y": 3, "label": "Cash Cow", "size": 100},
                        {"x": 1, "y": 2, "label": "Dog", "size": 60},
                        {"x": 8, "y": 9, "label": "Question Mark", "size": 80}
                    ],
                    "x_threshold": 5,
                    "y_threshold": 5,
                    "quadrant_labels": {"tl": "High Growth\nLow Share", "tr": "High Growth\nHigh Share",
                                       "bl": "Low Growth\nLow Share", "br": "Low Growth\nHigh Share"}
                }
            },
        }
    }
