"""
报告生成服务模块（Report Service）

本模块提供了报告生成和导出相关的业务逻辑，包括：
    - CSV 格式报告生成
    - Excel（.xlsx）格式报告生成
    - PDF 格式报告生成
    - HTML 格式报告生成
    - 分析结果文本摘要生成
    - 图表数据格式化导出
    - 报告内容增强（图表、摘要、结论）

依赖：
    - pandas 用于数据处理和 Excel 导出
    - csv 用于 CSV 格式生成
    - io.BytesIO / io.StringIO 用于内存中的文件操作
    - reportlab 用于 PDF 生成（可选）
"""

from typing import Optional, Dict, Any, List
from io import BytesIO, StringIO
import csv
import pandas as pd
from datetime import datetime


class ReportService:
    """
    报告生成服务类

    提供多种格式报告生成能力的静态方法集合。
    支持将分析结果导出为 CSV、Excel、PDF、HTML 或纯文本格式。
    """

    @staticmethod
    def generate_csv_report(data: List[Dict], filename: str = "report.csv") -> tuple:
        """
        生成 CSV 格式的报告。

        将字典列表转换为 CSV 格式的字符串，适合浏览器下载。

        Args:
            data: 要导出的数据列表，每个元素为一个字典（代表一行数据）。
            filename: 导出文件的文件名，默认为 "report.csv"。

        Returns:
            包含三个元素的元组：
                - CSV 内容字符串
                - 文件名字符串
                - MIME 类型字符串 "text/csv"

        Raises:
            ValueError: 当数据为空时抛出。
        """
        if not data:
            raise ValueError("No data to export")

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

        return output.getvalue(), filename, "text/csv"

    @staticmethod
    def generate_excel_report(data: List[Dict], filename: str = "report.xlsx") -> tuple:
        """
        生成 Excel（.xlsx）格式的报告。

        将字典列表转换为 Excel 二进制格式，适合浏览器下载。

        Args:
            data: 要导出的数据列表，每个元素为一个字典（代表一行数据）。
            filename: 导出文件的文件名，默认为 "report.xlsx"。

        Returns:
            包含三个元素的元组：
                - Excel 文件的二进制内容（bytes）
                - 文件名字符串
                - MIME 类型字符串

        Raises:
            ValueError: 当数据为空时抛出。
        """
        if not data:
            raise ValueError("No data to export")

        output = BytesIO()
        df = pd.DataFrame(data)
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)

        return output.getvalue(), filename, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    @staticmethod
    def generate_pdf_report(html_content: str, filename: str = "report.pdf") -> tuple:
        """
        生成 PDF 格式的报告。

        将 HTML 内容转换为 PDF 格式。使用 weasyprint 或 reportlab。
        如果依赖库不可用，返回一个提示信息。

        Args:
            html_content: HTML 格式的报告内容。
            filename: 导出文件的文件名，默认为 "report.pdf"。

        Returns:
            包含三个元素的元组：
                - PDF 文件的二进制内容（bytes）
                - 文件名字符串
                - MIME 类型字符串

        Raises:
            ImportError: 当 PDF 生成库不可用时抛出。
            ValueError: 当内容为空时抛出。
        """
        if not html_content:
            raise ValueError("No HTML content to convert")

        try:
            # 尝试使用 weasyprint（更好的 HTML 支持）
            from weasyprint import HTML

            output = BytesIO()
            HTML(string=html_content).write_pdf(output)
            output.seek(0)
            return output.getvalue(), filename, "application/pdf"

        except ImportError:
            try:
                # 回退到 reportlab（基础 PDF 生成）
                from reportlab.lib.pagesizes import A4
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
                from reportlab.lib.units import inch
                from reportlab.lib.enums import TA_LEFT

                output = BytesIO()
                doc = SimpleDocTemplate(output, pagesize=A4)
                styles = getSampleStyleSheet()
                story = []

                # 简单的 HTML 到文本转换
                import re
                text_content = re.sub(r"<[^>]+>", "", html_content)
                text_content = text_content.replace("&nbsp;", " ")
                text_content = text_content.replace("&lt;", "<")
                text_content = text_content.replace("&gt;", ">")
                text_content = text_content.replace("&amp;", "&")

                # 按段落分割
                paragraphs = text_content.split("\n")
                for para in paragraphs:
                    para = para.strip()
                    if para:
                        style = ParagraphStyle(
                            "Custom",
                            parent=styles["Normal"],
                            fontSize=10,
                            leading=14,
                            alignment=TA_LEFT,
                        )
                        story.append(Paragraph(para, style))
                        story.append(Spacer(1, 0.1 * inch))

                doc.build(story)
                output.seek(0)
                return output.getvalue(), filename, "application/pdf"

            except ImportError:
                raise ImportError(
                    "PDF generation requires weasyprint or reportlab. "
                    "Install with: pip install weasyprint or pip install reportlab"
                )

    @staticmethod
    def generate_html_report(html_content: str, filename: str = "report.html") -> tuple:
        """
        生成 HTML 格式的报告。

        Args:
            html_content: HTML 内容字符串。
            filename: 导出文件的文件名，默认为 "report.html"。

        Returns:
            包含三个元素的元组：
                - HTML 内容字符串
                - 文件名字符串
                - MIME 类型字符串
        """
        return html_content, filename, "text/html"

    @staticmethod
    def generate_summary_text(analysis_result: Dict) -> str:
        """
        根据分析结果生成纯文本摘要报告。

        生成格式化的文本报告，包含标题、生成时间、摘要和统计信息。

        Args:
            analysis_result: 分析结果字典，通常包含以下可选键：
                - summary: 分析摘要文本
                - stats: 统计信息字典

        Returns:
            格式化的纯文本报告字符串。
        """
        lines = []
        lines.append("=" * 50)
        lines.append("        DATA ANALYSIS REPORT")
        lines.append("=" * 50)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        if "summary" in analysis_result:
            lines.append("SUMMARY:")
            lines.append(analysis_result["summary"])
            lines.append("")

        if "stats" in analysis_result:
            lines.append("STATISTICS:")
            stats = analysis_result["stats"]
            for key, value in stats.items():
                if isinstance(value, float):
                    lines.append(f"  {key}: {value:.2f}")
                else:
                    lines.append(f"  {key}: {value}")
            lines.append("")

        lines.append("=" * 50)
        return "\n".join(lines)

    @staticmethod
    def format_chart_data_for_export(analysis_type: str, analysis_result: Dict) -> List[Dict]:
        """
        将图表数据格式化为可导出的表格数据。

        根据不同的分析类型（趋势、分布、对比），将图表用的数据结构
        转换为适合表格导出的扁平字典列表。

        Args:
            analysis_type: 分析类型字符串
            analysis_result: 分析结果字典，包含图表数据。

        Returns:
            扁平化的字典列表，每个字典代表一行数据。
        """
        export_data = []

        # 趋势分析数据
        if analysis_type == "trend" and "x_data" in analysis_result:
            for i, x_val in enumerate(analysis_result["x_data"]):
                row = {"x": x_val}
                for series in analysis_result.get("series", []):
                    if i < len(series.get("data", [])):
                        row[series.get("name", "value")] = series["data"][i]
                export_data.append(row)

        # 分布分析数据
        elif analysis_type == "distribution" and "histogram" in analysis_result:
            hist = analysis_result["histogram"]
            counts = hist.get("counts", [])
            bins = hist.get("bins", [])
            for i in range(min(len(counts), len(bins) - 1)):
                export_data.append({
                    "bin_start": bins[i],
                    "bin_end": bins[i + 1],
                    "count": counts[i]
                })

        # 对比分析数据
        elif analysis_type == "comparison" and "categories" in analysis_result:
            for i, category in enumerate(analysis_result["categories"]):
                if i < len(analysis_result.get("values", [])):
                    export_data.append({
                        "category": category,
                        "value": analysis_result["values"][i]
                    })

        return export_data

    @staticmethod
    def enhance_report_content(
        analysis_type: str,
        analysis_result: Dict,
        analysis_name: str,
    ) -> Dict[str, Any]:
        """
        增强报告内容，添加图表配置、摘要和结论。

        Args:
            analysis_type: 分析类型
            analysis_result: 原始分析结果
            analysis_name: 分析任务名称

        Returns:
            增强后的报告数据字典
        """
        enhanced = {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "analysis_name": analysis_name,
            "analysis_type": analysis_type,
            "summary": "",
            "stats": {},
            "charts": [],
            "tables": [],
            "conclusion": "",
        }

        # 提取摘要
        if "summary" in analysis_result:
            enhanced["summary"] = analysis_result["summary"]

        # 提取统计信息
        if "stats" in analysis_result:
            enhanced["stats"] = analysis_result["stats"]

        # 根据分析类型生成图表配置
        if analysis_type in ["trend", "time_series"]:
            enhanced["charts"].append({
                "chart_type": "line",
                "title": "趋势图",
                "data": analysis_result,
            })
            if "x_data" in analysis_result:
                enhanced["stats"]["data_points"] = len(analysis_result["x_data"])

        elif analysis_type in ["distribution", "histogram"]:
            enhanced["charts"].append({
                "chart_type": "bar",
                "title": "分布图",
                "data": analysis_result.get("histogram", {}),
            })

        elif analysis_type in ["comparison", "bar"]:
            enhanced["charts"].append({
                "chart_type": "bar",
                "title": "对比图",
                "data": analysis_result,
            })

        elif analysis_type in ["correlation", "scatter"]:
            enhanced["charts"].append({
                "chart_type": "scatter",
                "title": "相关性散点图",
                "data": analysis_result,
            })

        elif analysis_type in ["pie", "proportion"]:
            enhanced["charts"].append({
                "chart_type": "pie",
                "title": "比例图",
                "data": analysis_result,
            })

        elif analysis_type == "descriptive_stats":
            enhanced["stats"] = analysis_result.get("statistics", {})
            enhanced["summary"] = f"数据集包含 {analysis_result.get('count', 'N/A')} 条记录。"

        elif analysis_type.startswith("sklearn_"):
            # 机器学习分析
            if "metrics" in analysis_result:
                enhanced["stats"] = analysis_result["metrics"]
            if "feature_importance" in analysis_result:
                enhanced["charts"].append({
                    "chart_type": "bar",
                    "title": "特征重要性",
                    "data": {"features": analysis_result["feature_importance"]},
                })
            if "algorithm" in analysis_result:
                enhanced["stats"]["algorithm"] = analysis_result["algorithm"]

        elif analysis_type == "statistical_test":
            enhanced["test_type"] = analysis_result.get("test_type", "")
            enhanced["statistic"] = analysis_result.get("statistic")
            enhanced["p_value"] = analysis_result.get("p_value")
            enhanced["test_conclusion"] = analysis_result.get("conclusion", "")

        # 生成结论
        enhanced["conclusion"] = ReportService._generate_conclusion(
            analysis_type, enhanced
        )

        return enhanced

    @staticmethod
    def _generate_conclusion(analysis_type: str, data: Dict) -> str:
        """
        根据分析结果生成结论文本。

        Args:
            analysis_type: 分析类型
            data: 报告数据

        Returns:
            结论文本字符串
        """
        conclusions = []

        if analysis_type == "descriptive_stats":
            stats = data.get("stats", {})
            if "mean" in stats:
                conclusions.append(f"数据均值为 {stats['mean']:.2f}。")
            if "std" in stats:
                conclusions.append(f"标准差为 {stats['std']:.2f}，表示数据的离散程度。")

        elif analysis_type == "statistical_test":
            p_value = data.get("p_value")
            if p_value is not None:
                if p_value < 0.05:
                    conclusions.append(f"统计检验结果显著（p={p_value:.4f} < 0.05）。")
                else:
                    conclusions.append(f"统计检验结果不显著（p={p_value:.4f} >= 0.05）。")

        elif analysis_type.startswith("sklearn_classification"):
            metrics = data.get("stats", {})
            if "accuracy" in metrics:
                conclusions.append(f"分类模型准确率为 {metrics['accuracy']:.2%}。")
            if "f1_score" in metrics:
                conclusions.append(f"F1 分数为 {metrics['f1_score']:.4f}。")

        elif analysis_type.startswith("sklearn_regression"):
            metrics = data.get("stats", {})
            if "r2" in metrics:
                conclusions.append(f"模型 R² 为 {metrics['r2']:.4f}，表示模型的拟合优度。")
            if "rmse" in metrics:
                conclusions.append(f"均方根误差（RMSE）为 {metrics['rmse']:.4f}。")

        elif analysis_type.startswith("sklearn_clustering"):
            stats = data.get("stats", {})
            if "n_clusters" in stats:
                conclusions.append(f"数据被分为 {stats['n_clusters']} 个聚类。")

        if not conclusions:
            conclusions.append("分析已完成，请查看详细结果。")

        return " ".join(conclusions)
