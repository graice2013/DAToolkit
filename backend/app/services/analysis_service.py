"""
Analysis Service - Pure Python Implementation
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.models.analysis import Analysis
from app.models.dataset import Dataset
from app.schemas.analysis import AnalysisCreate, AnalysisUpdate
from datetime import datetime
import pandas as pd
import numpy as np


class AnalysisService:
    """Analysis Service"""

    @staticmethod
    def get_analysis_by_id(db: Session, analysis_id: str) -> Optional[Analysis]:
        return db.query(Analysis).filter(Analysis.id == analysis_id).first()

    @staticmethod
    def get_analyses_by_project(db: Session, project_id: str, skip: int = 0, limit: int = 100) -> List[Analysis]:
        return db.query(Analysis).filter(Analysis.project_id == project_id).offset(skip).limit(limit).all()

    @staticmethod
    def create_analysis(db: Session, analysis_data: AnalysisCreate) -> Analysis:
        analysis = Analysis(
            name=analysis_data.name,
            project_id=analysis_data.project_id,
            dataset_id=analysis_data.dataset_id,
            analysis_type=analysis_data.analysis_type,
            config=analysis_data.config,
            status="pending"
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        return analysis

    @staticmethod
    def update_analysis(db: Session, analysis_id: str, analysis_data: AnalysisUpdate) -> Optional[Analysis]:
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if not analysis:
            return None
        update_data = analysis_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(analysis, field, value)
        db.commit()
        db.refresh(analysis)
        return analysis

    @staticmethod
    def delete_analysis(db: Session, analysis_id: str) -> bool:
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if analysis:
            db.delete(analysis)
            db.commit()
            return True
        return False

    @staticmethod
    def execute_analysis(db: Session, analysis_id: str, df: pd.DataFrame) -> Optional[Analysis]:
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if not analysis:
            return None

        start_time = datetime.now()
        analysis.status = "running"
        analysis.progress = 10
        db.commit()

        try:
            result = AnalysisService._execute_by_type(
                analysis.analysis_type,
                df,
                analysis.config or {}
            )

            analysis.result = result
            analysis.summary = AnalysisService._generate_summary(analysis.analysis_type, result)
            analysis.status = "completed"
            analysis.progress = 100

        except Exception as e:
            analysis.status = "failed"
            analysis.error_message = str(e)

        analysis.completed_at = datetime.now()
        analysis.execution_time = (datetime.now() - start_time).total_seconds()
        db.commit()
        db.refresh(analysis)
        return analysis

    @staticmethod
    def _execute_by_type(analysis_type: str, df: pd.DataFrame, config: dict) -> dict:
        if analysis_type == "trend":
            return AnalysisService._trend_analysis(df, config)
        elif analysis_type == "comparison":
            return AnalysisService._comparison_analysis(df, config)
        elif analysis_type == "distribution":
            return AnalysisService._distribution_analysis(df, config)
        elif analysis_type == "correlation":
            return AnalysisService._correlation_analysis(df, config)
        elif analysis_type == "regression":
            return AnalysisService._regression_analysis(df, config)
        elif analysis_type == "clustering":
            return AnalysisService._clustering_analysis(df, config)
        else:
            return AnalysisService._descriptive_stats(df)

    @staticmethod
    def _trend_analysis(df: pd.DataFrame, config: dict) -> dict:
        x_col = config.get("x_axis", df.columns[0])
        y_col = config.get("y_axis", df.select_dtypes(include=[np.number]).columns[0])

        if x_col not in df.columns or y_col not in df.columns:
            return {"error": "Columns not found"}

        grouped = df.groupby(x_col)[y_col].agg(["mean", "sum", "count"]).reset_index()

        return {
            "x_data": grouped[x_col].tolist(),
            "series": [
                {"name": y_col, "data": grouped[y_col].tolist()}
            ],
            "stats": {
                "total": float(grouped[y_col].sum()),
                "average": float(grouped[y_col].mean()),
                "trend": "positive" if len(grouped) > 1 and grouped[y_col].iloc[-1] > grouped[y_col].iloc[0] else "negative"
            }
        }

    @staticmethod
    def _comparison_analysis(df: pd.DataFrame, config: dict) -> dict:
        group_col = config.get("group_axis", df.columns[0])
        value_col = config.get("y_axis", df.select_dtypes(include=[np.number]).columns[0])

        if group_col not in df.columns or value_col not in df.columns:
            return {"error": "Columns not found"}

        grouped = df.groupby(group_col)[value_col].agg(["mean", "sum", "count"]).reset_index()

        return {
            "categories": grouped[group_col].tolist(),
            "values": grouped["sum"].tolist(),
            "comparison": {
                "max": float(grouped["sum"].max()),
                "min": float(grouped["sum"].min()),
                "average": float(grouped["sum"].mean())
            }
        }

    @staticmethod
    def _distribution_analysis(df: pd.DataFrame, config: dict) -> dict:
        column = config.get("column", df.select_dtypes(include=[np.number]).columns[0])

        if column not in df.columns:
            return {"error": "Column not found"}

        data = df[column].dropna()
        counts, bins = np.histogram(data, bins=10)

        return {
            "column": column,
            "histogram": {
                "counts": counts.tolist(),
                "bins": bins.tolist()
            },
            "stats": {
                "mean": float(data.mean()),
                "median": float(data.median()),
                "std": float(data.std()),
                "min": float(data.min()),
                "max": float(data.max())
            }
        }

    @staticmethod
    def _correlation_analysis(df: pd.DataFrame, config: dict) -> dict:
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()

        if len(numeric_columns) < 2:
            return {"error": "Need at least 2 numeric columns"}

        corr_matrix = df[numeric_columns].corr()
        strong_correlations = []

        for i in range(len(numeric_columns)):
            for j in range(i + 1, len(numeric_columns)):
                val = corr_matrix.iloc[i, j]
                if abs(val) > 0.5:
                    strong_correlations.append({
                        "x": numeric_columns[i],
                        "y": numeric_columns[j],
                        "correlation": float(val),
                        "strength": "strong" if abs(val) > 0.7 else "moderate"
                    })

        return {
            "matrix": corr_matrix.to_dict(),
            "columns": numeric_columns,
            "strong_correlations": strong_correlations
        }

    @staticmethod
    def _regression_analysis(df: pd.DataFrame, config: dict) -> dict:
        x_col = config.get("x_axis", df.select_dtypes(include=[np.number]).columns[0])
        y_col = config.get("y_axis", df.select_dtypes(include=[np.number]).columns[1])

        if x_col not in df.columns or y_col not in df.columns:
            return {"error": "Columns not found"}

        data = df[[x_col, y_col]].dropna()

        if len(data) < 2:
            return {"error": "Not enough data"}

        X = data[x_col].values
        y = data[y_col].values
        n = len(X)

        mean_x = X.mean()
        mean_y = y.mean()

        numerator = sum((X[i] - mean_x) * (y[i] - mean_y) for i in range(n))
        denominator = sum((X[i] - mean_x) ** 2 for i in range(n))

        if denominator == 0:
            return {"error": "Division by zero"}

        slope = numerator / denominator
        intercept = mean_y - slope * mean_x

        predictions = slope * X + intercept
        ss_tot = sum((y[i] - mean_y) ** 2 for i in range(n))
        ss_res = sum((y[i] - predictions[i]) ** 2 for i in range(n))
        r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else 0

        return {
            "coefficient": float(slope),
            "intercept": float(intercept),
            "r_squared": float(r_squared),
            "equation": f"{y_col} = {slope:.2f} * {x_col} + {intercept:.2f}",
            "predictions": predictions.tolist(),
            "actual": y.tolist()
        }

    @staticmethod
    def _clustering_analysis(df: pd.DataFrame, config: dict) -> dict:
        features = config.get("features", df.select_dtypes(include=[np.number]).columns.tolist())

        if len(features) < 1:
            return {"error": "Need at least 1 feature column"}

        data = df[features].dropna()

        if len(data) < 3:
            return {"error": "Not enough data"}

        n_clusters = config.get("n_clusters", 3)
        n_clusters = min(n_clusters, len(data))

        data_np = data.values
        np.random.seed(42)
        centroids = data_np[np.random.choice(len(data_np), n_clusters, replace=False)]

        max_iter = 100
        clusters = np.zeros(len(data_np), dtype=int)

        for _ in range(max_iter):
            distances = np.array([np.sqrt(((data_np - c) ** 2).sum(axis=1)) for c in centroids])
            new_clusters = np.argmin(distances, axis=0)

            if np.array_equal(clusters, new_clusters):
                break

            clusters = new_clusters

            for i in range(n_clusters):
                mask = clusters == i
                if mask.any():
                    centroids[i] = data_np[mask].mean(axis=0)

        inertia = sum(((data_np[i] - centroids[clusters[i]]) ** 2).sum() for i in range(len(data_np)))

        return {
            "clusters": clusters.tolist(),
            "features": features,
            "inertia": float(inertia),
            "cluster_counts": [int((clusters == i).sum()) for i in range(n_clusters)]
        }

    @staticmethod
    def _descriptive_stats(df: pd.DataFrame) -> dict:
        numeric_columns = df.select_dtypes(include=[np.number])
        stats = {}

        for col in numeric_columns.columns:
            data = numeric_columns[col].dropna()
            stats[col] = {
                "count": int(len(data)),
                "mean": float(data.mean()),
                "median": float(data.median()),
                "std": float(data.std()),
                "min": float(data.min()),
                "max": float(data.max())
            }

        return {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": stats
        }

    @staticmethod
    def _generate_summary(analysis_type: str, result: dict) -> str:
        if "error" in result:
            return result["error"]

        summaries = {
            "trend": "Trend analysis complete. Shows how the metric changes over time.",
            "comparison": "Comparison analysis complete. Highlights differences between categories.",
            "distribution": "Distribution analysis complete. Shows the spread of the data.",
            "correlation": "Correlation analysis complete. Identifies relationships between variables.",
            "regression": "Regression analysis complete. Creates predictive model.",
            "clustering": "Clustering analysis complete. Groups similar data points together."
        }

        return summaries.get(analysis_type, "Analysis completed successfully.")
