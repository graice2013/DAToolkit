"""
Chart API

Provides REST endpoints for generating general-purpose charts:
pie, bar, grouped_bar, stacked_bar, dual_axis, quadrant.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Any, Dict

from app.schemas.common import SuccessResponse
from app.visualization.chart_generator import ChartGenerator
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter(prefix="/chart", tags=["Chart"])


class ChartRequest(BaseModel):
    chart_type: str  # pie, bar, grouped_bar, stacked_bar, dual_axis, quadrant
    data: Dict[str, Any]
    format: str = "png"


SUPPORTED_CHART_TYPES = ["pie", "bar", "grouped_bar", "stacked_bar", "dual_axis", "quadrant"]


@router.post("/generate")
def generate_chart(
    req: ChartRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Generate a general-purpose chart image.

    Supported chart types: pie, bar, grouped_bar, stacked_bar, dual_axis, quadrant.
    Returns the image binary (PNG/SVG/PDF).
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


@router.get("/types")
def list_chart_types():
    """List all supported chart types with their required data structure."""
    return {
        "types": {
            "pie": {
                "description": "Pie / Donut chart",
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
                "description": "Simple bar chart (vertical or horizontal)",
                "required_fields": ["categories", "values"],
                "optional_fields": ["title", "xlabel", "ylabel", "horizontal", "show_values", "color"],
                "example": {
                    "categories": ["Q1", "Q2", "Q3", "Q4"],
                    "values": [100, 200, 150, 250],
                    "title": "Quarterly Revenue"
                }
            },
            "grouped_bar": {
                "description": "Grouped (clustered) bar chart for multi-series",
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
                "description": "Stacked bar chart for part-to-whole",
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
                "description": "Dual Y-axis chart (bar + line)",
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
                "description": "Four-quadrant scatter chart",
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
