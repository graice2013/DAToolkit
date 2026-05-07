"""
Report generation service
"""
from typing import Optional, Dict, Any, List
from io import BytesIO, StringIO
import csv
import pandas as pd


class ReportService:
    """Service for generating reports in various formats"""

    @staticmethod
    def generate_csv_report(data: List[Dict], filename: str = "report.csv") -> tuple:
        """Generate CSV report"""
        if not data:
            raise ValueError("No data to export")

        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

        return output.getvalue(), filename, "text/csv"

    @staticmethod
    def generate_excel_report(data: List[Dict], filename: str = "report.xlsx") -> tuple:
        """Generate Excel report"""
        if not data:
            raise ValueError("No data to export")

        output = BytesIO()
        df = pd.DataFrame(data)
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)

        return output.getvalue(), filename, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    @staticmethod
    def generate_summary_text(analysis_result: Dict) -> str:
        """Generate text summary from analysis result"""
        lines = []
        lines.append("=" * 50)
        lines.append("        DATA ANALYSIS REPORT")
        lines.append("=" * 50)
        lines.append(f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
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
        """Format chart data for export"""
        export_data = []

        if analysis_type == "trend" and "x_data" in analysis_result:
            for i, x_val in enumerate(analysis_result["x_data"]):
                row = {"x": x_val}
                for series in analysis_result.get("series", []):
                    if i < len(series.get("data", [])):
                        row[series.get("name", "value")] = series["data"][i]
                export_data.append(row)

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

        elif analysis_type == "comparison" and "categories" in analysis_result:
            for i, category in enumerate(analysis_result["categories"]):
                if i < len(analysis_result.get("values", [])):
                    export_data.append({
                        "category": category,
                        "value": analysis_result["values"][i]
                    })

        return export_data
