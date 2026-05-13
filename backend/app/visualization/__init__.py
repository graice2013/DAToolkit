"""
可视化模块初始化文件

本模块是 DataMind 智能数据分析平台的可视化子包，
提供学术风格的图表生成功能，基于 matplotlib 和 Nature 期刊配色方案。

主要组件：
    - theme: 学术主题配色与样式配置（SPC 语义颜色、字体、排版等）
    - chart_generator: 图表生成服务，支持趋势分析、相关性、回归、聚类等多种图表类型

使用示例：
    from app.visualization import ChartGenerator
    from app.visualization.theme import apply_academic_style

    # 应用全局学术样式
    apply_academic_style()

    # 生成图表
    image_bytes = ChartGenerator.generate_chart('trend', result_dict)
"""

from app.visualization.chart_generator import ChartGenerator
from app.visualization.theme import (
    apply_academic_style,
    get_color,
    get_colors,
    get_spc_color,
    get_spc_style,
    create_figure,
)

__all__ = [
    "ChartGenerator",
    "apply_academic_style",
    "get_color",
    "get_colors",
    "get_spc_color",
    "get_spc_style",
    "create_figure",
]
