"""
数据分析服务模块（Analysis Service）— 集成 scikit-learn 机器学习库

本模块提供了数据分析任务的核心业务逻辑，包括：

基础分析类型：
    - 趋势分析（trend）：分析指标随时间的变化趋势
    - 对比分析（comparison）：比较不同类别之间的差异
    - 分布分析（distribution）：分析数据的分布特征
    - 相关性分析（correlation）：识别变量之间的相关关系
    - 回归分析（regression）：一元线性回归分析
    - 聚类分析（clustering）：K-Means 聚类分析
    - 描述性统计（descriptive_stats）：基础统计指标计算

scikit-learn 机器学习分析类型：
    - 分类分析（sklearn_classification）：支持多种分类算法
    - 回归分析（sklearn_regression）：支持多种回归算法
    - 聚类分析（sklearn_clustering）：支持多种聚类算法
    - 降维分析（sklearn_dimensionality_reduction）：PCA、t-SNE 等
    - 模型选择（sklearn_model_selection）：网格搜索超参数调优

统计检验：
    - 统计假设检验（statistical_test）：支持 t 检验、ANOVA、卡方检验等

依赖：
    - SQLAlchemy ORM 用于数据库操作
    - pandas / numpy 用于数据处理
    - scikit-learn 用于机器学习算法
    - scipy 用于统计检验
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.models.analysis import Analysis
from app.models.dataset import Dataset
from app.schemas.analysis import AnalysisCreate, AnalysisUpdate
from datetime import datetime
import pandas as pd
import numpy as np

# ==================== scikit-learn 导入 ====================
# 数据集划分与模型评估
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
# 数据预处理
from sklearn.preprocessing import StandardScaler, LabelEncoder
# 评估指标
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, r2_score, mean_squared_error

# ==================== 分类模型 ====================
from sklearn.linear_model import LogisticRegression          # 逻辑回归
from sklearn.svm import SVC                                  # 支持向量机
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier  # 随机森林、梯度提升
from sklearn.neighbors import KNeighborsClassifier           # K近邻
from sklearn.naive_bayes import GaussianNB                   # 朴素贝叶斯
from sklearn.tree import DecisionTreeClassifier              # 决策树

# ==================== 回归模型 ====================
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet  # 线性回归、岭回归、Lasso、弹性网络
from sklearn.svm import SVR                                  # 支持向量回归
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor  # 随机森林回归、梯度提升回归
from sklearn.neighbors import KNeighborsRegressor            # K近邻回归

# ==================== 聚类模型 ====================
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering, MeanShift, SpectralClustering
from sklearn.mixture import GaussianMixture  # 高斯混合模型

# ==================== 降维方法 ====================
from sklearn.decomposition import PCA, LatentDirichletAllocation, TruncatedSVD
from sklearn.manifold import TSNE  # t-SNE 流形学习

# ==================== 统计检验 ====================
from scipy import stats


class AnalysisService:
    """
    数据分析服务类

    提供分析任务的 CRUD 操作、执行调度和结果生成的静态方法集合。
    每个分析任务归属于一个项目，并关联一个数据集。
    分析任务具有状态机：pending -> running -> completed/failed
    """

    @staticmethod
    def get_analysis_by_id(db: Session, analysis_id: str) -> Optional[Analysis]:
        """
        根据分析任务ID查询分析任务。

        Args:
            db: SQLAlchemy 数据库会话。
            analysis_id: 分析任务唯一标识符（UUID字符串）。

        Returns:
            找到的分析任务对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(Analysis).filter(Analysis.id == analysis_id).first()

    @staticmethod
    def get_analyses_by_project(db: Session, project_id: str, skip: int = 0, limit: int = 100) -> List[Analysis]:
        """
        查询指定项目下的分析任务列表。

        支持分页查询。

        Args:
            db: SQLAlchemy 数据库会话。
            project_id: 项目唯一标识符。
            skip: 跳过的记录数（用于分页偏移），默认为 0。
            limit: 返回的最大记录数，默认为 100。

        Returns:
            该项目下的分析任务列表。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(Analysis).filter(Analysis.project_id == project_id).offset(skip).limit(limit).all()

    @staticmethod
    def create_analysis(db: Session, analysis_data: AnalysisCreate) -> Analysis:
        """
        创建新的分析任务。

        将分析任务元数据写入数据库，初始状态设为 "pending"（待执行）。

        Args:
            db: SQLAlchemy 数据库会话。
            analysis_data: 分析任务创建数据（Pydantic 模式），包含
                           name、project_id、dataset_id、analysis_type、config 等字段。

        Returns:
            新创建的分析任务对象。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        analysis = Analysis(
            name=analysis_data.name,
            project_id=analysis_data.project_id,
            dataset_id=analysis_data.dataset_id,
            analysis_type=analysis_data.analysis_type,
            config=analysis_data.config,  # 分析配置参数（JSON 格式）
            status="pending"              # 初始状态为待执行
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        return analysis

    @staticmethod
    def update_analysis(db: Session, analysis_id: str, analysis_data: AnalysisUpdate) -> Optional[Analysis]:
        """
        更新分析任务信息。

        仅更新用户实际提供的字段。

        Args:
            db: SQLAlchemy 数据库会话。
            analysis_id: 要更新的分析任务唯一标识符。
            analysis_data: 分析任务更新数据（Pydantic 模式）。

        Returns:
            更新后的分析任务对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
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
        """
        删除分析任务。

        物理删除分析任务记录。

        Args:
            db: SQLAlchemy 数据库会话。
            analysis_id: 要删除的分析任务唯一标识符。

        Returns:
            删除成功返回 True，不存在返回 False。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if analysis:
            db.delete(analysis)
            db.commit()
            return True
        return False

    @staticmethod
    def execute_analysis(db: Session, analysis_id: str, df: pd.DataFrame) -> Optional[Analysis]:
        """
        执行分析任务。

        这是分析服务的核心方法，执行完整的分析流程：
        1. 将任务状态设为 "running"
        2. 根据分析类型分发到对应的处理方法
        3. 保存分析结果和摘要
        4. 更新任务状态为 "completed" 或 "failed"
        5. 记录执行时间

        Args:
            db: SQLAlchemy 数据库会话。
            analysis_id: 分析任务唯一标识符。
            df: 待分析的数据（pandas DataFrame）。

        Returns:
            更新后的分析任务对象（包含结果和状态），若任务不存在则返回 None。

        Raises:
            无显式异常，分析过程中的错误会被捕获并记录到 error_message 字段。
        """
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if not analysis:
            return None

        start_time = datetime.now()  # 记录开始时间
        analysis.status = "running"  # 状态切换为运行中
        analysis.progress = 10       # 进度设为 10%
        db.commit()

        try:
            # 根据分析类型执行对应的分析方法
            result = AnalysisService._execute_by_type(
                analysis.analysis_type,
                df,
                analysis.config or {}  # 分析配置，默认为空字典
            )

            # 保存分析结果
            analysis.result = result
            analysis.summary = AnalysisService._generate_summary(analysis.analysis_type, result)
            analysis.status = "completed"  # 状态切换为已完成
            analysis.progress = 100        # 进度设为 100%

        except Exception as e:
            analysis.status = "failed"             # 状态切换为失败
            analysis.error_message = str(e)        # 记录错误信息

        # 计算并记录执行时间
        analysis.completed_at = datetime.now()
        analysis.execution_time = (datetime.now() - start_time).total_seconds()
        db.commit()
        db.refresh(analysis)
        return analysis

    @staticmethod
    def _execute_by_type(analysis_type: str, df: pd.DataFrame, config: dict) -> dict:
        """
        根据分析类型分发到对应的处理方法。

        内部方法，作为分析类型与方法实现的分发器。

        Args:
            analysis_type: 分析类型字符串，支持以下值：
                - "trend": 趋势分析
                - "comparison": 对比分析
                - "distribution": 分布分析
                - "correlation": 相关性分析
                - "regression": 回归分析
                - "clustering": 聚类分析
                - "sklearn_classification": scikit-learn 分类
                - "sklearn_regression": scikit-learn 回归
                - "sklearn_clustering": scikit-learn 聚类
                - "sklearn_dimensionality_reduction": 降维分析
                - "sklearn_model_selection": 模型选择
                - "statistical_test": 统计检验
            df: 待分析的 DataFrame。
            config: 分析配置参数字典。

        Returns:
            分析结果字典，结构因分析类型而异。

        Raises:
            各分析方法可能抛出的异常。
        """
        # 基础分析类型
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
        # scikit-learn 机器学习分析类型
        elif analysis_type == "sklearn_classification":
            return AnalysisService._sklearn_classification(df, config)
        elif analysis_type == "sklearn_regression":
            return AnalysisService._sklearn_regression(df, config)
        elif analysis_type == "sklearn_clustering":
            return AnalysisService._sklearn_clustering(df, config)
        elif analysis_type == "sklearn_dimensionality_reduction":
            return AnalysisService._sklearn_dimensionality_reduction(df, config)
        elif analysis_type == "sklearn_model_selection":
            return AnalysisService._sklearn_model_selection(df, config)
        elif analysis_type == "statistical_test":
            return AnalysisService._statistical_test(df, config)
        else:
            # 默认执行描述性统计
            return AnalysisService._descriptive_stats(df)

    @staticmethod
    def _trend_analysis(df: pd.DataFrame, config: dict) -> dict:
        """
        趋势分析。

        分析指定指标随分组维度（通常是时间）的变化趋势，
        计算均值、总和、计数等聚合指标，并判断整体趋势方向。

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - x_axis: 分组列名（默认为第一列）
                - y_axis: 数值列名（默认为第一个数值列）

        Returns:
            趋势分析结果字典，包含：
                - x_data: x 轴数据列表
                - series: 数据系列列表
                - stats: 统计信息（总计、平均值、趋势方向）
        """
        x_col = config.get("x_axis", df.columns[0])  # x 轴列，默认第一列
        y_col = config.get("y_axis", df.select_dtypes(include=[np.number]).columns[0])  # y 轴列，默认第一个数值列

        if x_col not in df.columns or y_col not in df.columns:
            return {"error": "Columns not found"}

        # 按分组列聚合：计算均值、总和、计数
        grouped = df.groupby(x_col)[y_col].agg(["mean", "sum", "count"]).reset_index()

        return {
            "x_data": grouped[x_col].tolist(),  # x 轴数据
            "series": [
                {"name": y_col, "data": grouped[y_col].tolist()}  # 数据系列
            ],
            "stats": {
                "total": float(grouped[y_col].sum()),    # 总计
                "average": float(grouped[y_col].mean()), # 平均值
                # 判断趋势方向：比较最后一个值与第一个值
                "trend": "positive" if len(grouped) > 1 and grouped[y_col].iloc[-1] > grouped[y_col].iloc[0] else "negative"
            }
        }

    @staticmethod
    def _comparison_analysis(df: pd.DataFrame, config: dict) -> dict:
        """
        对比分析。

        按分组维度比较数值指标的差异，计算各组的总和、最大值、最小值和平均值。

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - group_axis: 分组列名（默认为第一列）
                - y_axis: 数值列名（默认为第一个数值列）

        Returns:
            对比分析结果字典，包含：
                - categories: 分组类别列表
                - values: 各组的总和值列表
                - comparison: 对比统计信息（最大值、最小值、平均值）
        """
        group_col = config.get("group_axis", df.columns[0])
        value_col = config.get("y_axis", df.select_dtypes(include=[np.number]).columns[0])

        if group_col not in df.columns or value_col not in df.columns:
            return {"error": "Columns not found"}

        # 按分组列聚合
        grouped = df.groupby(group_col)[value_col].agg(["mean", "sum", "count"]).reset_index()

        return {
            "categories": grouped[group_col].tolist(),  # 分组类别
            "values": grouped["sum"].tolist(),          # 各组总和
            "comparison": {
                "max": float(grouped["sum"].max()),     # 最大值
                "min": float(grouped["sum"].min()),     # 最小值
                "average": float(grouped["sum"].mean()) # 平均值
            }
        }

    @staticmethod
    def _distribution_analysis(df: pd.DataFrame, config: dict) -> dict:
        """
        分布分析。

        分析指定数值列的分布特征，生成直方图数据和基本统计量。

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - column: 要分析的列名（默认为第一个数值列）

        Returns:
            分布分析结果字典，包含：
                - column: 分析的列名
                - histogram: 直方图数据（频数和区间边界）
                - stats: 统计信息（均值、中位数、标准差、最小值、最大值）
        """
        column = config.get("column", df.select_dtypes(include=[np.number]).columns[0])

        if column not in df.columns:
            return {"error": "Column not found"}

        data = df[column].dropna()  # 去除缺失值
        counts, bins = np.histogram(data, bins=10)  # 计算10个区间的直方图

        return {
            "column": column,
            "histogram": {
                "counts": counts.tolist(),  # 各区间的频数
                "bins": bins.tolist()       # 区间边界
            },
            "stats": {
                "mean": float(data.mean()),   # 均值
                "median": float(data.median()), # 中位数
                "std": float(data.std()),     # 标准差
                "min": float(data.min()),     # 最小值
                "max": float(data.max())      # 最大值
            }
        }

    @staticmethod
    def _correlation_analysis(df: pd.DataFrame, config: dict) -> dict:
        """
        相关性分析。

        计算所有数值列之间的相关系数矩阵，并识别强相关关系（|r| > 0.5）。

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典（当前未使用特定配置项）。

        Returns:
            相关性分析结果字典，包含：
                - matrix: 相关系数矩阵（嵌套字典）
                - columns: 参与分析的数值列名列表
                - strong_correlations: 强相关关系列表（|r| > 0.5）
        """
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()

        if len(numeric_columns) < 2:
            return {"error": "Need at least 2 numeric columns"}

        corr_matrix = df[numeric_columns].corr()  # 计算相关系数矩阵
        strong_correlations = []

        # 遍历所有列对，找出强相关关系
        for i in range(len(numeric_columns)):
            for j in range(i + 1, len(numeric_columns)):
                val = corr_matrix.iloc[i, j]
                if abs(val) > 0.5:  # 相关系数绝对值大于 0.5 视为强相关
                    strong_correlations.append({
                        "x": numeric_columns[i],
                        "y": numeric_columns[j],
                        "correlation": float(val),
                        "strength": "strong" if abs(val) > 0.7 else "moderate"  # >0.7 为强，否则为中等
                    })

        return {
            "matrix": corr_matrix.to_dict(),
            "columns": numeric_columns,
            "strong_correlations": strong_correlations
        }

    @staticmethod
    def _regression_analysis(df: pd.DataFrame, config: dict) -> dict:
        """
        一元线性回归分析。

        使用最小二乘法对两个数值列进行线性回归，计算回归系数、截距和 R^2 值。

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - x_axis: 自变量列名（默认为第一个数值列）
                - y_axis: 因变量列名（默认为第二个数值列）

        Returns:
            回归分析结果字典，包含：
                - coefficient: 回归系数（斜率）
                - intercept: 截距
                - r_squared: 决定系数 R^2
                - equation: 回归方程字符串
                - predictions: 预测值列表
                - actual: 实际值列表
        """
        x_col = config.get("x_axis", df.select_dtypes(include=[np.number]).columns[0])
        y_col = config.get("y_axis", df.select_dtypes(include=[np.number]).columns[1])

        if x_col not in df.columns or y_col not in df.columns:
            return {"error": "Columns not found"}

        data = df[[x_col, y_col]].dropna()  # 去除缺失值

        if len(data) < 2:
            return {"error": "Not enough data"}

        X = data[x_col].values
        y = data[y_col].values
        n = len(X)

        mean_x = X.mean()
        mean_y = y.mean()

        # 计算最小二乘法的分子和分母
        numerator = sum((X[i] - mean_x) * (y[i] - mean_y) for i in range(n))
        denominator = sum((X[i] - mean_x) ** 2 for i in range(n))

        if denominator == 0:
            return {"error": "Division by zero"}

        slope = numerator / denominator       # 回归系数（斜率）
        intercept = mean_y - slope * mean_x   # 截距

        predictions = slope * X + intercept    # 计算预测值
        ss_tot = sum((y[i] - mean_y) ** 2 for i in range(n))          # 总平方和
        ss_res = sum((y[i] - predictions[i]) ** 2 for i in range(n))  # 残差平方和
        r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else 0         # 决定系数 R^2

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
        """
        K-Means 聚类分析。

        使用手写的 K-Means 算法对数值特征进行聚类，计算聚类标签和惯性值。

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - features: 特征列名列表（默认为所有数值列）
                - n_clusters: 聚类数（默认为 3）

        Returns:
            聚类分析结果字典，包含：
                - clusters: 每个样本的聚类标签列表
                - features: 使用的特征列名列表
                - inertia: 惯性值（簇内平方和）
                - cluster_counts: 各聚类的样本数列表
        """
        features = config.get("features", df.select_dtypes(include=[np.number]).columns.tolist())

        if len(features) < 1:
            return {"error": "Need at least 1 feature column"}

        data = df[features].dropna()

        if len(data) < 3:
            return {"error": "Not enough data"}

        n_clusters = config.get("n_clusters", 3)
        n_clusters = min(n_clusters, len(data))  # 聚类数不能超过样本数

        data_np = data.values
        np.random.seed(42)  # 设置随机种子以确保可复现性
        # 随机选择初始质心
        centroids = data_np[np.random.choice(len(data_np), n_clusters, replace=False)]

        max_iter = 100  # 最大迭代次数
        clusters = np.zeros(len(data_np), dtype=int)

        # K-Means 迭代
        for _ in range(max_iter):
            # 计算每个样本到各质心的距离
            distances = np.array([np.sqrt(((data_np - c) ** 2).sum(axis=1)) for c in centroids])
            new_clusters = np.argmin(distances, axis=0)  # 分配到最近的质心

            if np.array_equal(clusters, new_clusters):
                break  # 聚类标签不再变化，收敛

            clusters = new_clusters

            # 更新质心为各簇的均值
            for i in range(n_clusters):
                mask = clusters == i
                if mask.any():
                    centroids[i] = data_np[mask].mean(axis=0)

        # 计算惯性值（所有样本到其质心的距离平方和）
        inertia = sum(((data_np[i] - centroids[clusters[i]]) ** 2).sum() for i in range(len(data_np)))

        return {
            "clusters": clusters.tolist(),
            "features": features,
            "inertia": float(inertia),
            "cluster_counts": [int((clusters == i).sum()) for i in range(n_clusters)]
        }

    @staticmethod
    def _descriptive_stats(df: pd.DataFrame) -> dict:
        """
        描述性统计分析。

        计算所有数值列的基本统计量：计数、均值、中位数、标准差、最小值、最大值。

        Args:
            df: 待分析的 DataFrame。

        Returns:
            描述性统计结果字典，包含：
                - total_rows: 总行数
                - total_columns: 总列数
                - columns: 各列的统计信息字典
        """
        numeric_columns = df.select_dtypes(include=[np.number])
        stats = {}

        for col in numeric_columns.columns:
            data = numeric_columns[col].dropna()
            stats[col] = {
                "count": int(len(data)),        # 非空计数
                "mean": float(data.mean()),      # 均值
                "median": float(data.median()),  # 中位数
                "std": float(data.std()),        # 标准差
                "min": float(data.min()),        # 最小值
                "max": float(data.max())         # 最大值
            }

        return {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": stats
        }

    # ==================== 统计假设检验 ====================

    @staticmethod
    def _statistical_test(df: pd.DataFrame, config: dict) -> dict:
        """
        统计假设检验。

        在分组之间进行统计假设检验，支持自动选择或手动指定检验方法。

        支持的检验方法（自动选择或手动指定）：
            - Independent t-test（独立样本 t 检验）：2 组，连续变量，正态分布
            - Welch's t-test（韦尔奇 t 检验）：2 组，连续变量，方差不齐
            - One-way ANOVA（单因素方差分析）：3+ 组，连续变量，正态分布
            - Mann-Whitney U（曼-惠特尼 U 检验）：2 组，连续变量，非参数
            - Kruskal-Wallis（克鲁斯卡尔-沃利斯检验）：3+ 组，连续变量，非参数
            - Chi-square test（卡方检验）：分类变量 x 分类变量
            - Fisher's exact test（费希尔精确检验）：分类变量，小样本

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - group_column: 分组列名
                - value_column: 目标列名（连续变量或分类变量）
                - test: 指定检验方法（可选），省略则自动选择
                - alpha: 显著性水平（默认 0.05）

        Returns:
            统计检验结果字典，包含：
                - test: 使用的检验方法名称
                - statistic_type: 统计量类型
                - statistic_value: 统计量值
                - p_value: p 值
                - significant: 是否显著（p < alpha）
                - effect_size: 效应量
                - effect_size_type: 效应量类型
                - conclusion: 中文结论描述
                - group_descriptive: 各组描述性统计
        """
        group_col = config.get("group_column")
        value_col = config.get("value_column")
        test = config.get("test", "auto")  # 默认自动选择检验方法
        alpha = config.get("alpha", 0.05)  # 默认显著性水平

        # --- 输入验证 ---
        if not group_col or group_col not in df.columns:
            return {"error": f"分组列 '{group_col}' 不存在"}
        if not value_col or value_col not in df.columns:
            return {"error": f"目标列 '{value_col}' 不存在"}

        clean = df[[group_col, value_col]].dropna()
        if len(clean) < 5:
            return {"error": "有效数据不足（至少需要 5 条）"}

        groups = clean.groupby(group_col)[value_col]
        group_names = list(groups.groups.keys())
        n_groups = len(group_names)

        if n_groups < 2:
            return {"error": f"分组列 '{group_col}' 至少需要 2 个组，当前仅 {n_groups} 个"}

        # --- 判断目标列是否为数值类型 ---
        is_numeric = pd.api.types.is_numeric_dtype(clean[value_col])

        # --- 自动选择检验方法 ---
        if test == "auto":
            test = AnalysisService._auto_select_test(
                is_numeric, n_groups, clean, group_col, value_col
            )

        # --- 执行选定的检验 ---
        group_data = [clean[clean[group_col] == name][value_col].values for name in group_names]
        result = AnalysisService._run_test(
            test, group_data, group_names, clean, group_col, value_col, alpha, is_numeric
        )
        return result

    @staticmethod
    def _auto_select_test(
        is_numeric: bool, n_groups: int,
        df: pd.DataFrame, group_col: str, value_col: str
    ) -> str:
        """
        自动选择最合适的统计检验方法。

        基于数据特征（变量类型、组数、正态性、方差齐性）自动选择检验方法。

        Args:
            is_numeric: 目标列是否为数值类型。
            n_groups: 分组数量。
            df: 清洗后的 DataFrame。
            group_col: 分组列名。
            value_col: 目标列名。

        Returns:
            推荐的检验方法名称字符串。
        """
        if not is_numeric:
            # 两列均为分类变量 -> 卡方检验
            table = pd.crosstab(df[group_col], df[value_col])
            if table.size == 0:
                return "chi_square"
            if table.min().min() < 5:
                return "fisher_exact"  # 期望频数小于 5，使用费希尔精确检验
            return "chi_square"

        # 目标列为数值类型
        group_data = [g[1].values for g in df.groupby(group_col)[value_col]]

        # 正态性检验（Shapiro-Wilk，最大 5000 个样本）
        largest = max(group_data, key=len)
        sample = largest if len(largest) <= 5000 else np.random.choice(largest, 5000, replace=False)
        _, p_normal = stats.shapiro(sample)
        is_normal = p_normal > 0.05  # p > 0.05 认为符合正态分布

        if n_groups == 2:
            # 方差齐性检验（Levene 检验）
            _, p_levene = stats.levene(*group_data)
            if is_normal and p_levene > 0.05:
                return "ttest_ind"       # 正态 + 方差齐 -> 独立样本 t 检验
            elif is_normal:
                return "welch_ttest"     # 正态 + 方差不齐 -> 韦尔奇 t 检验
            else:
                return "mann_whitney_u"  # 非正态 -> 曼-惠特尼 U 检验
        else:
            if is_normal:
                return "anova"            # 正态 -> 单因素方差分析
            else:
                return "kruskal_wallis"   # 非正态 -> 克鲁斯卡尔-沃利斯检验

    @staticmethod
    def _run_test(
        test: str, group_data: list, group_names: list,
        clean: pd.DataFrame, group_col: str, value_col: str,
        alpha: float, is_numeric: bool
    ) -> dict:
        """
        执行指定的统计检验并返回结构化结果。

        Args:
            test: 检验方法名称。
            group_data: 各组的数据数组列表。
            group_names: 各组的名称列表。
            clean: 清洗后的 DataFrame。
            group_col: 分组列名。
            value_col: 目标列名。
            alpha: 显著性水平。
            is_numeric: 目标列是否为数值类型。

        Returns:
            检验结果字典，包含统计量、p 值、效应量和结论。

        Raises:
            无显式异常，不支持的检验方法返回错误字典。
        """

        # 基础结果结构
        base = {
            "test": test,
            "group_column": group_col,
            "value_column": value_col,
            "alpha": alpha,
            "n_groups": len(group_names),
            "group_names": group_names,
            "group_sizes": [len(g) for g in group_data],
            "total_samples": len(clean),
        }

        # ---- 参数检验：2 组 ----
        if test == "ttest_ind":
            stat, p = stats.ttest_ind(*group_data, equal_var=True)
            d = AnalysisService._cohens_d(group_data[0], group_data[1])  # Cohen's d 效应量
            base.update({
                "statistic_type": "t",
                "statistic_value": float(stat),
                "p_value": float(p),
                "significant": bool(p < alpha),
                "effect_size": float(d),
                "effect_size_type": "Cohen's d",
                "conclusion": AnalysisService._fmt_conclusion(p, alpha, d, "Cohen's d"),
                "group_descriptive": AnalysisService._group_descriptive(group_names, group_data),
            })

        elif test == "welch_ttest":
            stat, p = stats.ttest_ind(*group_data, equal_var=False)  # 不假设方差齐性
            d = AnalysisService._cohens_d(group_data[0], group_data[1])
            base.update({
                "statistic_type": "t (Welch)",
                "statistic_value": float(stat),
                "p_value": float(p),
                "significant": bool(p < alpha),
                "effect_size": float(d),
                "effect_size_type": "Cohen's d",
                "conclusion": AnalysisService._fmt_conclusion(p, alpha, d, "Cohen's d"),
                "group_descriptive": AnalysisService._group_descriptive(group_names, group_data),
            })

        # ---- 参数检验：3+ 组 ----
        elif test == "anova":
            stat, p = stats.f_oneway(*group_data)
            # 计算 Eta-squared 效应量
            all_vals = np.concatenate(group_data)
            grand_mean = all_vals.mean()
            ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in group_data)
            ss_total = np.sum((all_vals - grand_mean) ** 2)
            eta_sq = ss_between / ss_total if ss_total != 0 else 0
            base.update({
                "statistic_type": "F",
                "statistic_value": float(stat),
                "p_value": float(p),
                "significant": bool(p < alpha),
                "effect_size": float(eta_sq),
                "effect_size_type": "Eta-squared",
                "conclusion": AnalysisService._fmt_conclusion(p, alpha, eta_sq, "Eta-squared"),
                "group_descriptive": AnalysisService._group_descriptive(group_names, group_data),
            })

        # ---- 非参数检验：2 组 ----
        elif test == "mann_whitney_u":
            stat, p = stats.mannwhitneyu(*group_data, alternative="two-sided")
            # 计算秩双列相关作为效应量
            n1, n2 = len(group_data[0]), len(group_data[1])
            r = 1 - (2 * stat) / (n1 * n2) if n1 * n2 != 0 else 0
            base.update({
                "statistic_type": "U",
                "statistic_value": float(stat),
                "p_value": float(p),
                "significant": bool(p < alpha),
                "effect_size": float(abs(r)),
                "effect_size_type": "Rank-biserial r",
                "conclusion": AnalysisService._fmt_conclusion(p, alpha, abs(r), "Rank-biserial r"),
                "group_descriptive": AnalysisService._group_descriptive(group_names, group_data),
            })

        # ---- 非参数检验：3+ 组 ----
        elif test == "kruskal_wallis":
            stat, p = stats.kruskal(*group_data)
            # 计算 Epsilon-squared 效应量
            all_vals = np.concatenate(group_data)
            n_total = len(all_vals)
            epsilon_sq = (stat - len(group_data) + 1) / (n_total - len(group_data)) if n_total != len(group_data) else 0
            base.update({
                "statistic_type": "H",
                "statistic_value": float(stat),
                "p_value": float(p),
                "significant": bool(p < alpha),
                "effect_size": float(max(epsilon_sq, 0)),
                "effect_size_type": "Epsilon-squared",
                "conclusion": AnalysisService._fmt_conclusion(p, alpha, max(epsilon_sq, 0), "Epsilon-squared"),
                "group_descriptive": AnalysisService._group_descriptive(group_names, group_data),
            })

        # ---- 分类变量检验 ----
        elif test == "chi_square":
            table = pd.crosstab(clean[group_col], clean[value_col])
            chi2, p, dof, expected = stats.chi2_contingency(table)
            # 计算 Cramer's V 效应量
            n = table.sum().sum()
            min_dim = min(table.shape[0] - 1, table.shape[1] - 1)
            cramers_v = np.sqrt(chi2 / (n * min_dim)) if n * min_dim > 0 else 0
            base.update({
                "statistic_type": "Chi-squared",
                "statistic_value": float(chi2),
                "p_value": float(p),
                "degrees_of_freedom": int(dof),
                "significant": bool(p < alpha),
                "effect_size": float(cramers_v),
                "effect_size_type": "Cramér's V",
                "conclusion": AnalysisService._fmt_conclusion(p, alpha, cramers_v, "Cramér's V"),
                "contingency_table": table.to_dict(),
            })

        elif test == "fisher_exact":
            table = pd.crosstab(clean[group_col], clean[value_col])
            # Fisher 精确检验仅适用于 2x2 列联表
            if table.shape == (2, 2):
                odds_ratio, p = stats.fisher_exact(table)
                base.update({
                    "statistic_type": "Odds ratio",
                    "statistic_value": float(odds_ratio),
                    "p_value": float(p),
                    "significant": bool(p < alpha),
                    "effect_size": float(abs(np.log(odds_ratio))) if odds_ratio > 0 else 0,
                    "effect_size_type": "Log odds ratio",
                    "conclusion": AnalysisService._fmt_conclusion(p, alpha, abs(np.log(odds_ratio)) if odds_ratio > 0 else 0, "Log odds ratio"),
                    "contingency_table": table.to_dict(),
                })
            else:
                # 表格超过 2x2 时，自动回退为卡方检验
                chi2, p, dof, expected = stats.chi2_contingency(table)
                n = table.sum().sum()
                min_dim = min(table.shape[0] - 1, table.shape[1] - 1)
                cramers_v = np.sqrt(chi2 / (n * min_dim)) if n * min_dim > 0 else 0
                base.update({
                    "test": "chi_square",
                    "statistic_type": "Chi-squared",
                    "statistic_value": float(chi2),
                    "p_value": float(p),
                    "degrees_of_freedom": int(dof),
                    "significant": bool(p < alpha),
                    "effect_size": float(cramers_v),
                    "effect_size_type": "Cramér's V",
                    "conclusion": AnalysisService._fmt_conclusion(p, alpha, cramers_v, "Cramér's V"),
                    "contingency_table": table.to_dict(),
                    "note": "表格超过 2x2，自动回退为卡方检验",
                })

        else:
            return {"error": f"不支持的检验方法: {test}"}

        return base

    # ==================== 辅助方法 ====================

    @staticmethod
    def _cohens_d(a: np.ndarray, b: np.ndarray) -> float:
        """
        计算 Cohen's d 效应量。

        用于衡量两组之间差异的标准化效应量。

        Args:
            a: 第一组数据数组。
            b: 第二组数据数组。

        Returns:
            Cohen's d 效应量值（绝对值），若合并标准差为 0 则返回 0.0。
        """
        n1, n2 = len(a), len(b)
        var1, var2 = np.var(a, ddof=1), np.var(b, ddof=1)  # 无偏方差
        pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))  # 合并标准差
        if pooled_std == 0:
            return 0.0
        return float(abs(np.mean(a) - np.mean(b)) / pooled_std)

    @staticmethod
    def _group_descriptive(names: list, data: list) -> dict:
        """
        计算各组的描述性统计信息。

        Args:
            names: 各组名称列表。
            data: 各组数据数组列表。

        Returns:
            各组描述性统计字典，键为组名，值为统计信息字典。
        """
        desc = {}
        for name, arr in zip(names, data):
            desc[str(name)] = {
                "n": int(len(arr)),                    # 样本量
                "mean": float(np.mean(arr)),           # 均值
                "std": float(np.std(arr, ddof=1)),     # 标准差（无偏）
                "median": float(np.median(arr)),       # 中位数
                "min": float(np.min(arr)),             # 最小值
                "max": float(np.max(arr)),             # 最大值
            }
        return desc

    @staticmethod
    def _fmt_conclusion(p: float, alpha: float, effect: float, effect_label: str) -> str:
        """
        生成中文格式的统计检验结论。

        根据显著性水平和效应量大小，生成易读的中文结论描述。

        Args:
            p: p 值。
            alpha: 显著性水平。
            effect: 效应量值。
            effect_label: 效应量类型名称。

        Returns:
            中文结论字符串，包含显著性判断和效应量解释。
        """
        sig = "显著" if p < alpha else "不显著"
        # 效应量大小的判断阈值
        small, medium, large = 0.2, 0.5, 0.8
        if effect_label in ("Cramér's V", "Eta-squared", "Epsilon-squared"):
            small, medium, large = 0.1, 0.3, 0.5  # 这些效应量的阈值不同
        if effect < small:
            size_desc = "极小"
        elif effect < medium:
            size_desc = "小"
        elif effect < large:
            size_desc = "中等"
        else:
            size_desc = "大"
        return (
            f"差异{sig}（p = {p:.4f}，α = {alpha}），"
            f"效应量（{effect_label}）= {effect:.4f}（{size_desc}）"
        )

    @staticmethod
    def _generate_summary(analysis_type: str, result: dict) -> str:
        """
        生成分析结果的摘要文本。

        Args:
            analysis_type: 分析类型字符串。
            result: 分析结果字典。

        Returns:
            摘要文本字符串。若结果中包含错误信息则返回错误描述。
        """
        if "error" in result:
            return result["error"]

        # 各分析类型的摘要模板
        summaries = {
            "trend": "Trend analysis complete. Shows how the metric changes over time.",
            "comparison": "Comparison analysis complete. Highlights differences between categories.",
            "distribution": "Distribution analysis complete. Shows the spread of the data.",
            "correlation": "Correlation analysis complete. Identifies relationships between variables.",
            "regression": "Regression analysis complete. Creates predictive model.",
            "clustering": "Clustering analysis complete. Groups similar data points together.",
            "sklearn_classification": "Scikit-learn classification complete. Machine learning model trained and evaluated.",
            "sklearn_regression": "Scikit-learn regression complete. Predictive model trained with cross-validation.",
            "sklearn_clustering": "Scikit-learn clustering complete. Advanced clustering algorithm applied.",
            "sklearn_dimensionality_reduction": "Dimensionality reduction complete. Data transformed to lower dimensions.",
            "sklearn_model_selection": "Model selection complete. Best hyperparameters found via grid search.",
            "statistical_test": "Statistical test complete. Significance and effect size reported."
        }

        return summaries.get(analysis_type, "Analysis completed successfully.")

    # ==================== scikit-learn 机器学习方法 ====================

    @staticmethod
    def _sklearn_classification(df: pd.DataFrame, config: dict) -> dict:
        """
        scikit-learn 分类分析。

        使用 scikit-learn 训练分类模型，支持多种算法，包含数据预处理、
        模型训练、预测评估和交叉验证的完整流程。

        支持的算法：
            - logistic_regression: 逻辑回归
            - svm: 支持向量机
            - random_forest: 随机森林
            - gradient_boosting: 梯度提升
            - knn: K 近邻
            - naive_bayes: 朴素贝叶斯
            - decision_tree: 决策树

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - target_column: 目标列名（必填）
                - feature_columns: 特征列名列表（可选，默认为所有数值列）
                - algorithm: 算法名称（默认 "random_forest"）
                - test_size: 测试集比例（默认 0.2）
                - cv_folds: 交叉验证折数（默认 5）

        Returns:
            分类分析结果字典，包含准确率、精确率、召回率、F1 值、
            交叉验证分数、特征重要性等。
        """
        target_col = config.get("target_column")
        feature_cols = config.get("feature_columns", [])
        algorithm = config.get("algorithm", "random_forest")
        test_size = config.get("test_size", 0.2)
        cv_folds = config.get("cv_folds", 5)

        if not target_col or target_col not in df.columns:
            return {"error": f"Target column '{target_col}' not found"}

        # 准备特征列
        if feature_cols:
            available_features = [col for col in feature_cols if col in df.columns]
            if not available_features:
                return {"error": "No valid feature columns found"}
        else:
            available_features = df.select_dtypes(include=[np.number]).columns.tolist()
            available_features = [col for col in available_features if col != target_col]

        # 处理分类目标变量：使用标签编码将字符串转为数值
        le = LabelEncoder()
        y = le.fit_transform(df[target_col].astype(str))

        # 准备特征矩阵，缺失值用均值填充
        X = df[available_features].copy()
        X = X.fillna(X.mean())

        if len(X) < 10:
            return {"error": "Not enough data for classification (minimum 10 samples)"}

        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)

        # 特征标准化
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)  # 在训练集上拟合
        X_test_scaled = scaler.transform(X_test)         # 在测试集上变换

        # 可用的分类模型字典
        models = {
            "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
            "svm": SVC(random_state=42),
            "random_forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "gradient_boosting": GradientBoostingClassifier(random_state=42),
            "knn": KNeighborsClassifier(),
            "naive_bayes": GaussianNB(),
            "decision_tree": DecisionTreeClassifier(random_state=42)
        }

        model = models.get(algorithm, RandomForestClassifier(n_estimators=100, random_state=42))

        # 训练模型
        model.fit(X_train_scaled, y_train)

        # 在测试集上预测
        y_pred = model.predict(X_test_scaled)

        # 交叉验证评估模型稳定性
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=min(cv_folds, len(X_train)))

        # 提取特征重要性（如果模型支持）
        feature_importance = None
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(available_features, model.feature_importances_.tolist()))

        return {
            "algorithm": algorithm,
            "accuracy": float(accuracy_score(y_test, y_pred)),      # 准确率
            "precision": float(precision_score(y_test, y_pred, average='weighted', zero_division=0)),  # 精确率
            "recall": float(recall_score(y_test, y_pred, average='weighted', zero_division=0)),        # 召回率
            "f1_score": float(f1_score(y_test, y_pred, average='weighted', zero_division=0)),          # F1 值
            "cv_mean": float(cv_scores.mean()),   # 交叉验证平均分
            "cv_std": float(cv_scores.std()),     # 交叉验证标准差
            "target_column": target_col,
            "feature_columns": available_features,
            "n_samples": len(X),
            "n_features": len(available_features),
            "n_classes": len(le.classes_),               # 类别数
            "class_names": le.classes_.tolist(),         # 类别名称列表
            "feature_importance": feature_importance,     # 特征重要性
            "train_size": len(X_train),
            "test_size": len(X_test)
        }

    @staticmethod
    def _sklearn_regression(df: pd.DataFrame, config: dict) -> dict:
        """
        scikit-learn 回归分析。

        使用 scikit-learn 训练回归模型，支持多种算法，包含数据预处理、
        模型训练、预测评估和交叉验证的完整流程。

        支持的算法：
            - linear: 线性回归
            - ridge: 岭回归
            - lasso: Lasso 回归
            - elastic_net: 弹性网络
            - svm: 支持向量回归
            - random_forest: 随机森林回归
            - gradient_boosting: 梯度提升回归
            - knn: K 近邻回归

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - target_column: 目标列名（必填）
                - feature_columns: 特征列名列表（可选）
                - algorithm: 算法名称（默认 "random_forest"）
                - test_size: 测试集比例（默认 0.2）
                - cv_folds: 交叉验证折数（默认 5）

        Returns:
            回归分析结果字典，包含 R^2、MSE、RMSE、交叉验证分数、特征重要性等。
        """
        target_col = config.get("target_column")
        feature_cols = config.get("feature_columns", [])
        algorithm = config.get("algorithm", "random_forest")
        test_size = config.get("test_size", 0.2)
        cv_folds = config.get("cv_folds", 5)

        if not target_col or target_col not in df.columns:
            return {"error": f"Target column '{target_col}' not found"}

        # 准备特征列
        if feature_cols:
            available_features = [col for col in feature_cols if col in df.columns]
            if not available_features:
                return {"error": "No valid feature columns found"}
        else:
            available_features = df.select_dtypes(include=[np.number]).columns.tolist()
            available_features = [col for col in available_features if col != target_col]

        # 准备数据
        X = df[available_features].copy()
        y = df[target_col].copy()
        X = X.fillna(X.mean())  # 特征缺失值用均值填充
        y = y.fillna(y.mean())  # 目标缺失值用均值填充

        if len(X) < 10:
            return {"error": "Not enough data for regression (minimum 10 samples)"}

        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)

        # 特征标准化
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # 可用的回归模型字典
        models = {
            "linear": LinearRegression(),
            "ridge": Ridge(random_state=42),
            "lasso": Lasso(random_state=42),
            "elastic_net": ElasticNet(random_state=42),
            "svm": SVR(),
            "random_forest": RandomForestRegressor(n_estimators=100, random_state=42),
            "gradient_boosting": GradientBoostingRegressor(random_state=42),
            "knn": KNeighborsRegressor()
        }

        model = models.get(algorithm, RandomForestRegressor(n_estimators=100, random_state=42))

        # 训练模型
        model.fit(X_train_scaled, y_train)

        # 在测试集上预测
        y_pred = model.predict(X_test_scaled)

        # 交叉验证（使用 R^2 作为评分标准）
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=min(cv_folds, len(X_train)), scoring='r2')

        # 提取特征重要性（树模型使用 feature_importances_，线性模型使用 coef_）
        feature_importance = None
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(available_features, model.feature_importances_.tolist()))
        elif hasattr(model, 'coef_'):
            feature_importance = dict(zip(available_features, model.coef_.tolist()))

        return {
            "algorithm": algorithm,
            "r2_score": float(r2_score(y_test, y_pred)),           # R^2 决定系数
            "mse": float(mean_squared_error(y_test, y_pred)),       # 均方误差
            "rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),  # 均方根误差
            "cv_mean": float(cv_scores.mean()),   # 交叉验证平均 R^2
            "cv_std": float(cv_scores.std()),     # 交叉验证标准差
            "target_column": target_col,
            "feature_columns": available_features,
            "n_samples": len(X),
            "n_features": len(available_features),
            "feature_importance": feature_importance,
            "train_size": len(X_train),
            "test_size": len(X_test)
        }

    @staticmethod
    def _sklearn_clustering(df: pd.DataFrame, config: dict) -> dict:
        """
        scikit-learn 聚类分析。

        使用 scikit-learn 的聚类算法对数据进行聚类，支持多种算法。

        支持的算法：
            - kmeans: K-Means 聚类
            - dbscan: DBSCAN 密度聚类
            - agglomerative: 层次聚类
            - mean_shift: 均值漂移
            - spectral: 谱聚类
            - gmm: 高斯混合模型

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - feature_columns: 特征列名列表（可选）
                - algorithm: 算法名称（默认 "kmeans"）
                - n_clusters: 聚类数（默认 3，部分算法自动确定）
                - eps: DBSCAN 的邻域半径（默认 0.5）
                - min_samples: DBSCAN 的最小样本数（默认 5）

        Returns:
            聚类分析结果字典，包含聚类标签、聚类数、轮廓系数等。
        """
        feature_cols = config.get("feature_columns", [])
        algorithm = config.get("algorithm", "kmeans")
        n_clusters = config.get("n_clusters", 3)

        # 准备特征列
        if feature_cols:
            available_features = [col for col in feature_cols if col in df.columns]
            if not available_features:
                return {"error": "No valid feature columns found"}
        else:
            available_features = df.select_dtypes(include=[np.number]).columns.tolist()

        # 准备数据
        X = df[available_features].copy()
        X = X.fillna(X.mean())

        if len(X) < 3:
            return {"error": "Not enough data for clustering (minimum 3 samples)"}

        # 特征标准化
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # 根据算法名称选择并配置模型
        if algorithm == "kmeans":
            model = KMeans(n_clusters=min(n_clusters, len(X)), random_state=42, n_init=10)
        elif algorithm == "dbscan":
            eps = config.get("eps", 0.5)
            min_samples = config.get("min_samples", 5)
            model = DBSCAN(eps=eps, min_samples=min_samples)
        elif algorithm == "agglomerative":
            model = AgglomerativeClustering(n_clusters=min(n_clusters, len(X)))
        elif algorithm == "mean_shift":
            model = MeanShift()
        elif algorithm == "spectral":
            model = SpectralClustering(n_clusters=min(n_clusters, len(X)), random_state=42)
        elif algorithm == "gmm":
            model = GaussianMixture(n_components=min(n_clusters, len(X)), random_state=42)
        else:
            model = KMeans(n_clusters=min(n_clusters, len(X)), random_state=42, n_init=10)

        # 训练模型并预测聚类标签
        labels = model.fit_predict(X_scaled)

        # 统计实际发现的聚类数（DBSCAN 的 -1 标签为噪声点）
        n_clusters_found = len(set(labels)) - (1 if -1 in labels else 0)
        cluster_counts = [int((labels == i).sum()) for i in range(n_clusters_found) if i in labels]

        # 计算轮廓系数（需要至少 2 个聚类）
        silhouette = None
        if n_clusters_found > 1 and len(set(labels)) > 1:
            from sklearn.metrics import silhouette_score
            try:
                silhouette = float(silhouette_score(X_scaled, labels))
            except:
                pass

        return {
            "algorithm": algorithm,
            "n_clusters": n_clusters_found,         # 实际聚类数
            "cluster_counts": cluster_counts,        # 各聚类样本数
            "labels": labels.tolist(),               # 聚类标签列表
            "feature_columns": available_features,
            "n_samples": len(X),
            "silhouette_score": silhouette,          # 轮廓系数（越接近 1 越好）
            "features": X_scaled.tolist()
        }

    @staticmethod
    def _sklearn_dimensionality_reduction(df: pd.DataFrame, config: dict) -> dict:
        """
        scikit-learn 降维分析。

        使用降维算法将高维数据映射到低维空间，用于可视化或特征压缩。

        支持的算法：
            - pca: 主成分分析
            - tsne: t-SNE 流形学习
            - svd: 截断奇异值分解
            - nmf: 非负矩阵分解（使用 LDA 实现）

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - feature_columns: 特征列名列表（可选）
                - algorithm: 算法名称（默认 "pca"）
                - n_components: 目标维度数（默认 2）

        Returns:
            降维分析结果字典，包含降维后的数据、解释方差比、主成分等。
        """
        feature_cols = config.get("feature_columns", [])
        algorithm = config.get("algorithm", "pca")
        n_components = config.get("n_components", 2)

        # 准备特征列
        if feature_cols:
            available_features = [col for col in feature_cols if col in df.columns]
            if not available_features:
                return {"error": "No valid feature columns found"}
        else:
            available_features = df.select_dtypes(include=[np.number]).columns.tolist()

        # 准备数据
        X = df[available_features].copy()
        X = X.fillna(X.mean())

        if len(X) < 3:
            return {"error": "Not enough data for dimensionality reduction"}

        # 特征标准化
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # 目标维度不能超过特征数或样本数-1
        n_components = min(n_components, len(available_features), len(X) - 1)

        # 根据算法选择降维方法
        if algorithm == "pca":
            model = PCA(n_components=n_components)
            X_transformed = model.fit_transform(X_scaled)
            explained_variance = model.explained_variance_ratio_.tolist()  # 各主成分解释方差比
            components = model.components_.tolist()  # 主成分系数
        elif algorithm == "tsne":
            perplexity = min(30, len(X) - 1)  # 困惑度不能超过样本数-1
            model = TSNE(n_components=n_components, perplexity=perplexity, random_state=42)
            X_transformed = model.fit_transform(X_scaled)
            explained_variance = None  # t-SNE 不提供解释方差比
            components = None
        elif algorithm == "svd":
            model = TruncatedSVD(n_components=n_components)
            X_transformed = model.fit_transform(X_scaled)
            explained_variance = model.explained_variance_ratio_.tolist()
            components = None
        elif algorithm == "nmf":
            # NMF 要求非负数据，将标准化后的数据平移到正值范围
            X_scaled = X_scaled - X_scaled.min() + 1e-8
            model = LatentDirichletAllocation(n_components=n_components, random_state=42)
            X_transformed = model.fit_transform(X_scaled)
            explained_variance = None
            components = None
        else:
            # 默认使用 PCA
            model = PCA(n_components=n_components)
            X_transformed = model.fit_transform(X_scaled)
            explained_variance = model.explained_variance_ratio_.tolist()
            components = model.components_.tolist()

        return {
            "algorithm": algorithm,
            "n_components": n_components,
            "original_dimensions": len(available_features),  # 原始维度
            "transformed_shape": list(X_transformed.shape),  # 降维后形状
            "explained_variance_ratio": explained_variance,   # 解释方差比
            "components": components,                         # 主成分/成分系数
            "feature_columns": available_features,
            "transformed_data": X_transformed.tolist()       # 降维后的数据
        }

    @staticmethod
    def _sklearn_model_selection(df: pd.DataFrame, config: dict) -> dict:
        """
        scikit-learn 模型选择（网格搜索超参数调优）。

        使用网格搜索（GridSearchCV）在指定的超参数空间中寻找最优模型配置。

        支持的算法和超参数：
            - random_forest: n_estimators x max_depth
            - svm: C x kernel

        Args:
            df: 待分析的 DataFrame。
            config: 配置字典，支持以下键：
                - target_column: 目标列名（必填）
                - feature_columns: 特征列名列表（可选）
                - algorithm: 算法名称（默认 "random_forest"）
                - task_type: 任务类型 "classification" 或 "regression"（默认 "classification"）

        Returns:
            模型选择结果字典，包含最优参数、最优分数和交叉验证详情。
        """
        target_col = config.get("target_column")
        feature_cols = config.get("feature_columns", [])
        algorithm = config.get("algorithm", "random_forest")
        task_type = config.get("task_type", "classification")  # 分类或回归

        if not target_col or target_col not in df.columns:
            return {"error": f"Target column '{target_col}' not found"}

        # 准备特征列
        if feature_cols:
            available_features = [col for col in feature_cols if col in df.columns]
            if not available_features:
                return {"error": "No valid feature columns found"}
        else:
            available_features = df.select_dtypes(include=[np.number]).columns.tolist()
            available_features = [col for col in available_features if col != target_col]

        # 准备数据
        X = df[available_features].copy()
        X = X.fillna(X.mean())

        # 根据任务类型处理目标变量
        if task_type == "classification":
            le = LabelEncoder()
            y = le.fit_transform(df[target_col].astype(str))  # 分类任务：标签编码
        else:
            y = df[target_col].copy()
            y = y.fillna(y.mean())  # 回归任务：均值填充

        # 特征标准化
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # 定义各算法的超参数搜索空间
        param_grids = {
            "random_forest": {
                "classification": {
                    "model": RandomForestClassifier(random_state=42),
                    "params": {"n_estimators": [50, 100, 200], "max_depth": [3, 5, 10, None]}
                },
                "regression": {
                    "model": RandomForestRegressor(random_state=42),
                    "params": {"n_estimators": [50, 100, 200], "max_depth": [3, 5, 10, None]}
                }
            },
            "svm": {
                "classification": {
                    "model": SVC(random_state=42),
                    "params": {"C": [0.1, 1, 10], "kernel": ["rbf", "linear"]}
                },
                "regression": {
                    "model": SVR(),
                    "params": {"C": [0.1, 1, 10], "kernel": ["rbf", "linear"]}
                }
            }
        }

        # 若算法不在支持列表中，默认使用 random_forest
        if algorithm not in param_grids:
            algorithm = "random_forest"

        model_config = param_grids[algorithm][task_type]
        # 创建网格搜索对象
        grid_search = GridSearchCV(
            model_config["model"],
            model_config["params"],
            cv=min(3, len(X)),  # 交叉验证折数，最多 3 折
            scoring='accuracy' if task_type == "classification" else 'r2',
            n_jobs=-1  # 使用所有 CPU 核心
        )

        # 执行网格搜索
        grid_search.fit(X_scaled, y)

        return {
            "algorithm": algorithm,
            "task_type": task_type,
            "best_params": grid_search.best_params_,  # 最优超参数
            "best_score": float(grid_search.best_score_),  # 最优分数
            "cv_results": {
                "mean_test_score": grid_search.cv_results_["mean_test_score"].tolist(),  # 各参数组合的平均分数
                "std_test_score": grid_search.cv_results_["std_test_score"].tolist(),    # 各参数组合的分数标准差
                "params": [str(p) for p in grid_search.cv_results_["params"]]           # 各参数组合
            },
            "target_column": target_col,
            "feature_columns": available_features,
            "n_samples": len(X),
            "n_features": len(available_features)
        }
