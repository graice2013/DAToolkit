"""
报告模板服务模块（Report Template Service）

本模块提供报告模板的管理和应用功能，包括：
    - 预设模板定义
    - 模板列表获取
    - 模板应用
    - HTML 内容生成
"""

from typing import Dict, Any, List, Optional
from app.schemas.report import ReportTemplate


# ==================== 预设模板定义 ====================

DEFAULT_TEMPLATES: Dict[str, Dict[str, Any]] = {
    "default": {
        "id": "default",
        "name": "默认模板",
        "description": "标准数据分析报告模板，包含摘要、数据表格、图表和结论",
        "category": "general",
        "sections": ["header", "summary", "statistics", "data", "charts", "conclusion"],
        "styles": {
            "primary_color": "#1890ff",
            "font_family": "Arial, sans-serif",
            "header_bg": "#f5f5f5",
        },
        "is_default": True,
    },
    "statistical": {
        "id": "statistical",
        "name": "统计分析报告",
        "description": "适用于统计检验和描述性统计的报告模板",
        "category": "statistics",
        "sections": ["header", "summary", "descriptive_stats", "test_results", "charts", "conclusion"],
        "styles": {
            "primary_color": "#52c41a",
            "font_family": "Georgia, serif",
            "header_bg": "#f6ffed",
        },
        "is_default": False,
    },
    "comparison": {
        "id": "comparison",
        "name": "对比分析报告",
        "description": "适用于多组数据对比分析的报告模板",
        "category": "analysis",
        "sections": ["header", "summary", "comparison_table", "charts", "insights", "conclusion"],
        "styles": {
            "primary_color": "#722ed1",
            "font_family": "Helvetica, sans-serif",
            "header_bg": "#f9f0ff",
        },
        "is_default": False,
    },
    "ml_report": {
        "id": "ml_report",
        "name": "机器学习报告",
        "description": "适用于分类、回归、聚类等机器学习任务的报告模板",
        "category": "machine_learning",
        "sections": ["header", "summary", "model_info", "metrics", "feature_importance", "charts", "conclusion"],
        "styles": {
            "primary_color": "#fa8c16",
            "font_family": "Consolas, monospace",
            "header_bg": "#fff7e6",
        },
        "is_default": False,
    },
    "minimal": {
        "id": "minimal",
        "name": "简洁报告",
        "description": "简洁的报告模板，仅包含关键信息",
        "category": "general",
        "sections": ["header", "summary", "data"],
        "styles": {
            "primary_color": "#595959",
            "font_family": "Arial, sans-serif",
            "header_bg": "#fafafa",
        },
        "is_default": False,
    },
}


class ReportTemplateService:
    """
    报告模板服务类

    提供模板管理和应用的静态方法集合。
    """

    @staticmethod
    def get_all_templates() -> List[ReportTemplate]:
        """
        获取所有可用模板列表。

        Returns:
            ReportTemplate 对象列表
        """
        return [ReportTemplate(**template) for template in DEFAULT_TEMPLATES.values()]

    @staticmethod
    def get_template_by_id(template_id: str) -> Optional[ReportTemplate]:
        """
        根据 ID 获取模板。

        Args:
            template_id: 模板 ID

        Returns:
            ReportTemplate 对象，不存在则返回 None
        """
        template_data = DEFAULT_TEMPLATES.get(template_id)
        if template_data:
            return ReportTemplate(**template_data)
        return None

    @staticmethod
    def get_default_template() -> ReportTemplate:
        """
        获取默认模板。

        Returns:
            默认的 ReportTemplate 对象
        """
        return ReportTemplate(**DEFAULT_TEMPLATES["default"])

    @staticmethod
    def apply_template(
        template: ReportTemplate,
        report_data: Dict[str, Any],
        analysis_name: str,
        analysis_type: str,
    ) -> Dict[str, Any]:
        """
        应用模板生成报告内容结构。

        Args:
            template: 报告模板
            report_data: 报告数据（包含统计信息、图表等）
            analysis_name: 分析任务名称
            analysis_type: 分析类型

        Returns:
            结构化的报告内容字典
        """
        sections_content = {}
        template_sections = template.sections

        # 生成各章节内容
        for section in template_sections:
            if section == "header":
                sections_content["header"] = {
                    "title": f"{analysis_name} - 分析报告",
                    "subtitle": f"分析类型: {analysis_type}",
                    "generated_at": report_data.get("generated_at"),
                }
            elif section == "summary":
                sections_content["summary"] = {
                    "content": report_data.get("summary", "暂无摘要"),
                }
            elif section == "statistics" or section == "descriptive_stats":
                sections_content["statistics"] = {
                    "data": report_data.get("stats", {}),
                }
            elif section == "data" or section == "comparison_table":
                sections_content["data"] = {
                    "tables": report_data.get("tables", []),
                    "row_count": report_data.get("row_count", 0),
                    "column_count": report_data.get("column_count", 0),
                }
            elif section == "charts":
                sections_content["charts"] = {
                    "items": report_data.get("charts", []),
                }
            elif section == "test_results":
                sections_content["test_results"] = {
                    "test_type": report_data.get("test_type"),
                    "statistic": report_data.get("statistic"),
                    "p_value": report_data.get("p_value"),
                    "conclusion": report_data.get("test_conclusion"),
                }
            elif section == "model_info":
                sections_content["model_info"] = {
                    "algorithm": report_data.get("algorithm"),
                    "parameters": report_data.get("parameters", {}),
                }
            elif section == "metrics":
                sections_content["metrics"] = {
                    "data": report_data.get("metrics", {}),
                }
            elif section == "feature_importance":
                sections_content["feature_importance"] = {
                    "features": report_data.get("feature_importance", []),
                }
            elif section == "insights":
                sections_content["insights"] = {
                    "items": report_data.get("insights", []),
                }
            elif section == "conclusion":
                sections_content["conclusion"] = {
                    "content": report_data.get("conclusion", "分析完成。"),
                }

        return {
            "template_id": template.id,
            "template_name": template.name,
            "sections": sections_content,
            "styles": template.styles,
        }

    @staticmethod
    def generate_html_content(
        template: ReportTemplate,
        report_content: Dict[str, Any],
        report_name: str,
    ) -> str:
        """
        根据模板和报告内容生成 HTML。

        Args:
            template: 报告模板
            report_content: 报告内容结构
            report_name: 报告名称

        Returns:
            HTML 字符串
        """
        styles = template.styles
        primary_color = styles.get("primary_color", "#1890ff")
        font_family = styles.get("font_family", "Arial, sans-serif")
        header_bg = styles.get("header_bg", "#f5f5f5")

        html_parts = [
            "<!DOCTYPE html>",
            "<html lang='zh-CN'>",
            "<head>",
            "    <meta charset='UTF-8'>",
            f"    <title>{report_name}</title>",
            "    <style>",
            "        * { margin: 0; padding: 0; box-sizing: border-box; }",
            f"        body {{ font-family: {font_family}; line-height: 1.6; color: #333; padding: 20px; }}",
            f"        .container {{ max-width: 900px; margin: 0 auto; }}",
            f"        .header {{ background: {header_bg}; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}",
            f"        .header h1 {{ color: {primary_color}; font-size: 24px; }}",
            "        .header p { color: #666; margin-top: 5px; }",
            "        .section { margin-bottom: 25px; padding: 15px; background: #fff; border: 1px solid #eee; border-radius: 8px; }",
            f"        .section-title {{ color: {primary_color}; font-size: 18px; border-bottom: 2px solid {primary_color}; padding-bottom: 10px; margin-bottom: 15px; }}",
            "        .stats-table { width: 100%; border-collapse: collapse; margin-top: 10px; }",
            "        .stats-table th, .stats-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }",
            "        .stats-table th { background: #f9f9f9; }",
            "        .metric-card { display: inline-block; background: #f5f5f5; padding: 15px; margin: 5px; border-radius: 8px; min-width: 120px; }",
            "        .metric-value { font-size: 24px; font-weight: bold; color: #333; }",
            "        .metric-label { font-size: 12px; color: #666; }",
            "        .chart-placeholder { background: #fafafa; padding: 40px; text-align: center; border: 2px dashed #ddd; border-radius: 8px; }",
            "        .conclusion { background: #e6f7ff; border-left: 4px solid #1890ff; padding: 15px; }",
            "        .footer { text-align: center; color: #999; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; }",
            "    </style>",
            "</head>",
            "<body>",
            "    <div class='container'>",
        ]

        # 添加各章节内容
        sections = report_content.get("sections", {})

        for section_name, section_data in sections.items():
            if section_name == "header":
                title = section_data.get("title", report_name)
                subtitle = section_data.get("subtitle", "")
                generated_at = section_data.get("generated_at", "")
                html_parts.extend([
                    "        <div class='header'>",
                    f"            <h1>{title}</h1>",
                    f"            <p>{subtitle}</p>",
                    f"            <p>生成时间: {generated_at}</p>" if generated_at else "",
                    "        </div>",
                ])
            elif section_name == "summary":
                content = section_data.get("content", "")
                html_parts.extend([
                    "        <div class='section'>",
                    "            <h2 class='section-title'>📋 摘要</h2>",
                    f"            <p>{content}</p>",
                    "        </div>",
                ])
            elif section_name == "statistics":
                stats_data = section_data.get("data", {})
                if stats_data:
                    html_parts.append("        <div class='section'>")
                    html_parts.append("            <h2 class='section-title'>📊 统计信息</h2>")
                    html_parts.append("            <table class='stats-table'>")
                    html_parts.append("                <tr><th>指标</th><th>值</th></tr>")
                    for key, value in stats_data.items():
                        if isinstance(value, float):
                            html_parts.append(f"                <tr><td>{key}</td><td>{value:.4f}</td></tr>")
                        else:
                            html_parts.append(f"                <tr><td>{key}</td><td>{value}</td></tr>")
                    html_parts.append("            </table>")
                    html_parts.append("        </div>")
            elif section_name == "metrics":
                metrics_data = section_data.get("data", {})
                if metrics_data:
                    html_parts.append("        <div class='section'>")
                    html_parts.append("            <h2 class='section-title'>📈 评估指标</h2>")
                    html_parts.append("            <div style='display: flex; flex-wrap: wrap;'>")
                    for key, value in metrics_data.items():
                        if isinstance(value, float):
                            html_parts.append(f"                <div class='metric-card'><div class='metric-value'>{value:.4f}</div><div class='metric-label'>{key}</div></div>")
                        else:
                            html_parts.append(f"                <div class='metric-card'><div class='metric-value'>{value}</div><div class='metric-label'>{key}</div></div>")
                    html_parts.append("            </div>")
                    html_parts.append("        </div>")
            elif section_name == "charts":
                charts_items = section_data.get("items", [])
                html_parts.append("        <div class='section'>")
                html_parts.append("            <h2 class='section-title'>📉 图表</h2>")
                if charts_items:
                    for chart in charts_items:
                        chart_title = chart.get("title", "图表")
                        html_parts.append(f"            <div class='chart-placeholder'>图表: {chart_title}</div>")
                else:
                    html_parts.append("            <p>暂无图表数据</p>")
                html_parts.append("        </div>")
            elif section_name == "data":
                tables = section_data.get("tables", [])
                row_count = section_data.get("row_count", 0)
                col_count = section_data.get("column_count", 0)
                html_parts.append("        <div class='section'>")
                html_parts.append("            <h2 class='section-title'>📋 数据概览</h2>")
                html_parts.append(f"            <p>数据规模: {row_count} 行 × {col_count} 列</p>")
                if tables:
                    html_parts.append("            <p>包含 {0} 个数据表</p>".format(len(tables)))
                html_parts.append("        </div>")
            elif section_name == "test_results":
                test_type = section_data.get("test_type", "")
                statistic = section_data.get("statistic")
                p_value = section_data.get("p_value")
                conclusion = section_data.get("conclusion", "")
                html_parts.append("        <div class='section'>")
                html_parts.append("            <h2 class='section-title'>🔬 检验结果</h2>")
                if test_type:
                    html_parts.append(f"            <p><strong>检验类型:</strong> {test_type}</p>")
                if statistic is not None:
                    html_parts.append(f"            <p><strong>统计量:</strong> {statistic:.4f}</p>")
                if p_value is not None:
                    html_parts.append(f"            <p><strong>P 值:</strong> {p_value:.4f}</p>")
                if conclusion:
                    html_parts.append(f"            <p><strong>结论:</strong> {conclusion}</p>")
                html_parts.append("        </div>")
            elif section_name == "model_info":
                algorithm = section_data.get("algorithm", "")
                parameters = section_data.get("parameters", {})
                html_parts.append("        <div class='section'>")
                html_parts.append("            <h2 class='section-title'>🤖 模型信息</h2>")
                html_parts.append(f"            <p><strong>算法:</strong> {algorithm}</p>")
                if parameters:
                    html_parts.append("            <p><strong>参数:</strong></p>")
                    html_parts.append("            <pre style='background:#f5f5f5;padding:10px;border-radius:4px;'>")
                    html_parts.append(f"                {parameters}</pre>")
                html_parts.append("        </div>")
            elif section_name == "feature_importance":
                features = section_data.get("features", [])
                if features:
                    html_parts.append("        <div class='section'>")
                    html_parts.append("            <h2 class='section-title'>🎯 特征重要性</h2>")
                    html_parts.append("            <table class='stats-table'>")
                    html_parts.append("                <tr><th>特征</th><th>重要性</th></tr>")
                    for feature in features[:10]:  # 最多显示前10个
                        name = feature.get("name", "")
                        importance = feature.get("importance", 0)
                        html_parts.append(f"                <tr><td>{name}</td><td>{importance:.4f}</td></tr>")
                    html_parts.append("            </table>")
                    html_parts.append("        </div>")
            elif section_name == "insights":
                items = section_data.get("items", [])
                if items:
                    html_parts.append("        <div class='section'>")
                    html_parts.append("            <h2 class='section-title'>💡 洞察发现</h2>")
                    html_parts.append("            <ul style='padding-left: 20px;'>")
                    for item in items:
                        html_parts.append(f"                <li>{item}</li>")
                    html_parts.append("            </ul>")
                    html_parts.append("        </div>")
            elif section_name == "conclusion":
                content = section_data.get("content", "")
                html_parts.extend([
                    "        <div class='section conclusion'>",
                    "            <h2 class='section-title'>✅ 结论</h2>",
                    f"            <p>{content}</p>",
                    "        </div>",
                ])

        # 添加页脚
        html_parts.extend([
            "        <div class='footer'>",
            "            <p>由 DataMind 智能数据分析平台生成</p>",
            "        </div>",
            "    </div>",
            "</body>",
            "</html>",
        ])

        return "\n".join(html_parts)
