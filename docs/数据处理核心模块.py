"""
数据处理核心模块 (Data Processing Core Modules)

本模块提供了一套完整的数据处理工具集，包括：
- 数据加载：支持多种格式（Excel、CSV、JSON、Parquet）的数据加载
- 数据清洗：检测并修复数据质量问题（缺失值、异常值、重复值等）
- 统计分析：提供描述性统计、趋势分析、对比分析、分布分析、相关性分析等功能

主要组件：
- DataIssue: 数据质量问题数据类
- CleaningReport: 数据清洗报告数据类
- DataLoader: 数据加载器类
- DataCleaner: 数据清洗器类
- StatisticsAnalyzer: 统计分析器类

作者: DataMind Team
版本: 1.0.0
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
import hashlib
import json


@dataclass
class DataIssue:
    """
    数据质量问题数据类
    
    用于记录和描述数据集中发现的各种质量问题，包括缺失值、异常值、重复值等。
    
    属性:
        issue_type (str): 问题类型，如 'missing_values', 'outliers', 'duplicates'
        column (str): 问题所在的列名，如果是整行问题则为 '_all_'
        description (str): 问题的详细描述
        count (int): 问题记录的数量
        percentage (float): 问题记录占总记录的百分比
    """
    issue_type: str
    column: str
    description: str
    count: int
    percentage: float


@dataclass
class CleaningReport:
    """
    数据清洗报告数据类
    
    记录数据清洗过程的详细信息和结果统计。
    
    属性:
        original_rows (int): 原始数据的行数
        cleaned_rows (int): 清洗后的数据行数
        removed_rows (int): 被移除的行数
        issues_fixed (List[str]): 已修复的问题类型列表
        transformations (List[str]): 应用的转换操作列表
    """
    original_rows: int
    cleaned_rows: int
    removed_rows: int
    issues_fixed: List[str]
    transformations: List[str]


class DataLoader:
    """
    数据加载器类
    
    提供从多种文件格式加载数据的功能，支持 Excel、CSV、JSON、Parquet 等格式。
    同时提供列信息获取和数据哈希计算功能。
    
    属性:
        SUPPORTED_FORMATS (List[str]): 支持的文件格式列表
    """

    # 类属性：定义支持的文件格式
    SUPPORTED_FORMATS = ['excel', 'csv', 'json', 'parquet']

    def load(self, file_path: str, file_type: str, **kwargs) -> pd.DataFrame:
        """
        根据文件类型加载数据
        
        这是一个通用加载方法，根据 file_type 参数自动调用对应的专用加载方法。
        
        参数:
            file_path (str): 数据文件的完整路径
            file_type (str): 文件类型，必须是 SUPPORTED_FORMATS 中的值
            **kwargs: 传递给具体加载方法的额外参数
        
        返回:
            pd.DataFrame: 加载的数据框
        
        异常:
            ValueError: 当 file_type 不在支持列表中时抛出
        """
        if file_type == 'excel':
            return self.load_excel(file_path, **kwargs)
        elif file_type == 'csv':
            return self.load_csv(file_path, **kwargs)
        elif file_type == 'json':
            return self.load_json(file_path, **kwargs)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def load_excel(self, file_path: str, sheet_name: int = 0, **kwargs) -> pd.DataFrame:
        """
        加载 Excel 文件
        
        使用 pandas 的 read_excel 方法读取 Excel 文件。
        
        参数:
            file_path (str): Excel 文件的完整路径
            sheet_name (int, 可选): 工作表索引，默认为 0（第一个工作表）
            **kwargs: 传递给 pd.read_excel 的额外参数
        
        返回:
            pd.DataFrame: Excel 数据
        """
        return pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)

    def load_csv(self, file_path: str, encoding: str = 'utf-8', **kwargs) -> pd.DataFrame:
        """
        加载 CSV 文件
        
        使用 pandas 的 read_csv 方法读取 CSV 文件。
        
        参数:
            file_path (str): CSV 文件的完整路径
            encoding (str, 可选): 文件编码，默认为 'utf-8'
            **kwargs: 传递给 pd.read_csv 的额外参数
        
        返回:
            pd.DataFrame: CSV 数据
        """
        return pd.read_csv(file_path, encoding=encoding, **kwargs)

    def load_json(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        加载 JSON 文件
        
        使用 pandas 的 read_json 方法读取 JSON 文件。
        
        参数:
            file_path (str): JSON 文件的完整路径
            **kwargs: 传递给 pd.read_json 的额外参数
        
        返回:
            pd.DataFrame: JSON 数据
        """
        return pd.read_json(file_path, **kwargs)

    def get_column_info(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        获取数据框的列信息
        
        分析数据框的每一列，提取列名、数据类型、是否可空、唯一值数量和样本值等信息。
        
        参数:
            df (pd.DataFrame): 要分析的数据框
        
        返回:
            List[Dict[str, Any]]: 每列的信息字典列表，每个字典包含：
                - name: 列名
                - type: 数据类型
                - nullable: 是否包含空值
                - unique_count: 唯一值数量
                - sample: 前5个非空样本值
        """
        info = []
        for col in df.columns:
            col_info = {
                'name': col,
                'type': str(df[col].dtype),
                'nullable': df[col].isna().any(),
                'unique_count': df[col].nunique(),
                'sample': df[col].dropna().head(5).tolist()
            }
            info.append(col_info)
        return info

    def compute_hash(self, df: pd.DataFrame) -> str:
        """
        计算数据框的哈希值
        
        用于数据变更检测，通过计算数据的 MD5 哈希值来判断数据是否发生变化。
        
        参数:
            df (pd.DataFrame): 要计算哈希的数据框
        
        返回:
            str: MD5 哈希值的十六进制字符串
        """
        content = df.to_json(orient='records')
        return hashlib.md5(content.encode()).hexdigest()


class DataCleaner:
    """
    数据清洗器类
    
    提供多种数据清洗策略，包括：
    - 数据质量问题检测
    - 缺失值处理
    - 重复值删除
    - 异常值处理
    - 数据格式标准化
    
    支持自定义配置，可根据需求灵活组合不同的清洗策略。
    """

    def detect_issues(self, df: pd.DataFrame) -> List[DataIssue]:
        """
        检测数据质量问题
        
        扫描数据框，识别以下问题：
        - 缺失值：统计每列的缺失值数量和比例
        - 异常值：使用 IQR 方法检测数值列的异常值
        - 重复行：统计完全重复的行数
        
        参数:
            df (pd.DataFrame): 要检查的数据框
        
        返回:
            List[DataIssue]: 发现的问题列表
        """
        issues = []

        # 遍历每一列，检查缺失值和异常值
        for col in df.columns:
            # 计算缺失值数量和百分比
            missing_count = df[col].isna().sum()
            missing_pct = missing_count / len(df) * 100

            if missing_pct > 0:
                issues.append(DataIssue(
                    issue_type='missing_values',
                    column=col,
                    description=f'{missing_count} missing values ({missing_pct:.1f}%)',
                    count=missing_count,
                    percentage=missing_pct
                ))

            # 对数值列使用 IQR 方法检测异常值
            if df[col].dtype in ['int64', 'float64']:
                q1 = df[col].quantile(0.25)  # 第一四分位数
                q3 = df[col].quantile(0.75)  # 第三四分位数
                iqr = q3 - q1  # 四分位距
                # 超出 1.5 * IQR 范围的值视为异常值
                outliers = ((df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)).sum()
                if outliers > 0:
                    issues.append(DataIssue(
                        issue_type='outliers',
                        column=col,
                        description=f'{outliers} outliers detected',
                        count=outliers,
                        percentage=outliers / len(df) * 100
                    ))

        # 检查重复行
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            issues.append(DataIssue(
                issue_type='duplicates',
                column='_all_',
                description=f'{duplicates} duplicate rows',
                count=duplicates,
                percentage=duplicates / len(df) * 100
            ))

        return issues

    def handle_missing_values(self, df: pd.DataFrame, strategy: str = 'auto') -> pd.DataFrame:
        """
        处理缺失值
        
        根据指定的策略处理数据中的缺失值。
        
        参数:
            df (pd.DataFrame): 要处理的数据框
            strategy (str, 可选): 处理策略，可选值：
                - 'auto': 自动选择（数值列用中位数，非数值列用众数）
                - 'drop': 删除包含缺失值的行
                - 'zero': 数值列填充 0
                - 'mean': 数值列填充平均值
                - 'median': 数值列填充中位数
        
        返回:
            pd.DataFrame: 处理后的数据框
        """
        df = df.copy()

        for col in df.columns:
            if df[col].isna().any():
                if strategy == 'auto':
                    # 自动策略：数值列用中位数，非数值列用众数
                    if df[col].dtype in ['int64', 'float64']:
                        df[col].fillna(df[col].median(), inplace=True)
                    else:
                        df[col].fillna(df[col].mode().iloc[0] if len(df[col].mode()) > 0 else 'Unknown', inplace=True)
                elif strategy == 'drop':
                    # 删除包含缺失值的行
                    df.dropna(subset=[col], inplace=True)
                elif strategy == 'zero' and df[col].dtype in ['int64', 'float64']:
                    # 数值列填充 0
                    df[col].fillna(0, inplace=True)
                elif strategy == 'mean' and df[col].dtype in ['int64', 'float64']:
                    # 数值列填充平均值
                    df[col].fillna(df[col].mean(), inplace=True)
                elif strategy == 'median' and df[col].dtype in ['int64', 'float64']:
                    # 数值列填充中位数
                    df[col].fillna(df[col].median(), inplace=True)

        return df

    def remove_duplicates(self, df: pd.DataFrame, subset: List[str] = None) -> Tuple[pd.DataFrame, int]:
        """
        删除重复行
        
        根据指定的列删除重复行，如果不指定列则比较所有列。
        
        参数:
            df (pd.DataFrame): 要处理的数据框
            subset (List[str], 可选): 用于判断重复的列名列表，None 表示使用所有列
        
        返回:
            Tuple[pd.DataFrame, int]: 包含两个元素：
                - 处理后的数据框
                - 被删除的行数
        """
        original_count = len(df)
        df = df.drop_duplicates(subset=subset)
        removed_count = original_count - len(df)
        return df, removed_count

    def handle_outliers(self, df: pd.DataFrame, columns: List[str] = None, method: str = 'iqr') -> pd.DataFrame:
        """
        处理异常值
        
        根据指定的方法和列处理数据中的异常值。
        
        参数:
            df (pd.DataFrame): 要处理的数据框
            columns (List[str], 可选): 要处理的列名列表，None 表示所有数值列
            method (str, 可选): 异常值检测方法，可选值：
                - 'iqr': 使用 IQR（四分位距）方法，超出 1.5 * IQR 范围的值视为异常值
                - 'zscore': 使用 Z-Score 方法，绝对值大于 3 的视为异常值
        
        返回:
            pd.DataFrame: 处理后的数据框（已移除异常值行）
        """
        df = df.copy()
        # 如果没有指定列，则选择所有数值列
        columns = columns or df.select_dtypes(include=[np.number]).columns.tolist()

        for col in columns:
            if df[col].dtype in ['int64', 'float64']:
                if method == 'iqr':
                    # IQR 方法
                    q1 = df[col].quantile(0.25)
                    q3 = df[col].quantile(0.75)
                    iqr = q3 - q1
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    # 只保留在边界范围内的数据
                    df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
                elif method == 'zscore':
                    # Z-Score 方法
                    mean = df[col].mean()
                    std = df[col].std()
                    # 只保留 Z-Score 绝对值小于等于 3 的数据
                    df = df[(df[col] - mean).abs() <= 3 * std]

        return df

    def standardize_formats(self, df: pd.DataFrame, rules: Dict[str, str] = None) -> pd.DataFrame:
        """
        标准化数据格式
        
        根据规则字典对指定列进行格式标准化处理。
        
        参数:
            df (pd.DataFrame): 要处理的数据框
            rules (Dict[str, str], 可选): 格式规则字典，键为列名，值为规则类型：
                - 'lowercase': 转换为小写
                - 'uppercase': 转换为大写
                - 'strip': 去除首尾空白
                - 'datetime': 转换为日期时间格式
                - 'numeric': 转换为数值格式
        
        返回:
            pd.DataFrame: 处理后的数据框
        """
        df = df.copy()
        rules = rules or {}

        for col, standard_type in rules.items():
            # 跳过不存在的列
            if col not in df.columns:
                continue

            if standard_type == 'lowercase':
                # 转换为小写
                df[col] = df[col].astype(str).str.lower()
            elif standard_type == 'uppercase':
                # 转换为大写
                df[col] = df[col].astype(str).str.upper()
            elif standard_type == 'strip':
                # 去除首尾空白
                df[col] = df[col].astype(str).str.strip()
            elif standard_type == 'datetime':
                # 转换为日期时间格式，无法转换的设为 NaT
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif standard_type == 'numeric':
                # 转换为数值格式，无法转换的设为 NaN
                df[col] = pd.to_numeric(df[col], errors='coerce')

        return df

    def clean(self, df: pd.DataFrame, config: Dict[str, Any] = None) -> Tuple[pd.DataFrame, CleaningReport]:
        """
        执行完整的数据清洗流程
        
        根据配置执行一系列清洗操作，并生成清洗报告。
        
        参数:
            df (pd.DataFrame): 要清洗的数据框
            config (Dict[str, Any], 可选): 清洗配置字典，可包含：
                - remove_duplicates (bool): 是否删除重复行，默认 True
                - handle_missing (bool): 是否处理缺失值，默认 True
                - missing_strategy (str): 缺失值处理策略，默认 'auto'
                - handle_outliers (bool): 是否处理异常值，默认 False
                - outlier_method (str): 异常值处理方法，默认 'iqr'
                - standardize_formats (Dict): 格式标准化规则
        
        返回:
            Tuple[pd.DataFrame, CleaningReport]: 包含两个元素：
                - 清洗后的数据框
                - 清洗报告对象
        """
        config = config or {}
        original_rows = len(df)

        transformations = []
        issues_fixed = []

        # 步骤1：删除重复行
        if config.get('remove_duplicates', True):
            df, removed = self.remove_duplicates(df)
            if removed > 0:
                transformations.append(f'Removed {removed} duplicate rows')

        # 步骤2：处理缺失值
        if config.get('handle_missing', True):
            df = self.handle_missing_values(df, strategy=config.get('missing_strategy', 'auto'))
            issues_fixed.append('missing_values')

        # 步骤3：处理异常值
        if config.get('handle_outliers', False):
            df = self.handle_outliers(df, method=config.get('outlier_method', 'iqr'))
            transformations.append('Handled outliers')

        # 步骤4：标准化格式
        if config.get('standardize_formats'):
            df = self.standardize_formats(df, config['standardize_formats'])
            transformations.append('Standardized formats')

        # 生成清洗报告
        report = CleaningReport(
            original_rows=original_rows,
            cleaned_rows=len(df),
            removed_rows=original_rows - len(df),
            issues_fixed=issues_fixed,
            transformations=transformations
        )

        return df, report


class StatisticsAnalyzer:
    """
    统计分析器类
    
    提供多种统计分析方法，包括：
    - 描述性统计：计算数值列的基本统计指标
    - 趋势分析：分析数据随时间或其他维度的变化趋势
    - 对比分析：按维度分组比较指标
    - 分布分析：分析单变量的分布特征
    - 相关性分析：计算变量间的相关系数
    """

    def descriptive_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        计算描述性统计
        
        对数据框中的所有数值列计算描述性统计指标。
        
        参数:
            df (pd.DataFrame): 要分析的数据框
        
        返回:
            Dict[str, Any]: 包含以下键的字典：
                - numeric_columns: 数值列数量
                - total_rows: 总行数
                - statistics: 每列的统计指标字典，包括 count、mean、std、min、q25、median、q75、max、sum
        """
        # 获取所有数值列
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        stats = {}
        for col in numeric_cols:
            stats[col] = {
                'count': int(df[col].count()),      # 非空值数量
                'mean': float(df[col].mean()),      # 平均值
                'std': float(df[col].std()),        # 标准差
                'min': float(df[col].min()),        # 最小值
                'q25': float(df[col].quantile(0.25)),  # 第一四分位数
                'median': float(df[col].median()),  # 中位数
                'q75': float(df[col].quantile(0.75)),  # 第三四分位数
                'max': float(df[col].max()),        # 最大值
                'sum': float(df[col].sum())         # 总和
            }

        return {
            'numeric_columns': len(numeric_cols),
            'total_rows': len(df),
            'statistics': stats
        }

    def trend_analysis(self, df: pd.DataFrame, x: str, y: str, group_by: str = None) -> Dict[str, Any]:
        """
        执行趋势分析
        
        分析 y 变量随 x 变量的变化趋势，支持按 group_by 列分组。
        
        参数:
            df (pd.DataFrame): 要分析的数据框
            x (str): X 轴变量（通常是时间或类别）
            y (str): Y 轴变量（要分析的指标）
            group_by (str, 可选): 分组列名，None 表示不分组
        
        返回:
            Dict[str, Any]: 包含以下键的字典：
                - x_data: X 轴数据列表
                - series: 系列数据列表，每个系列包含 name 和 data
                - summary: 汇总信息，包括 total（总和）、avg（平均值）、trend（趋势方向）
        """
        if group_by:
            # 按 x 和 group_by 分组，计算 y 的总和，然后展开
            result = df.groupby([x, group_by])[y].sum().unstack()
        else:
            # 只按 x 分组，计算 y 的总和
            result = df.groupby(x)[y].sum()

        return {
            'x_data': result.index.tolist(),
            'series': [
                {'name': col, 'data': result[col].tolist()}
                for col in result.columns
            ] if group_by else [{'name': y, 'data': result.tolist()}],
            'summary': {
                'total': float(result.sum()),
                'avg': float(result.mean()),
                # 根据首尾值判断趋势方向
                'trend': 'increasing' if result.iloc[-1] > result.iloc[0] else 'decreasing'
            }
        }

    def comparison_analysis(self, df: pd.DataFrame, dimensions: List[str], metric: str) -> Dict[str, Any]:
        """
        执行对比分析
        
        按指定维度分组，对指标进行汇总统计。
        
        参数:
            df (pd.DataFrame): 要分析的数据框
            dimensions (List[str]): 维度列名列表（分组依据）
            metric (str): 要分析的指标列名
        
        返回:
            Dict[str, Any]: 包含以下键的字典：
                - dimensions: 维度列表
                - metric: 指标名称
                - data: 分组后的数据记录列表
                - summary: 汇总信息，包括 total（总和）、avg（平均值）
        """
        # 按维度分组，计算指标的总和、平均值和计数
        grouped = df.groupby(dimensions)[metric].agg(['sum', 'mean', 'count'])
        grouped = grouped.reset_index()

        return {
            'dimensions': dimensions,
            'metric': metric,
            'data': grouped.to_dict('records'),
            'summary': {
                'total': float(grouped['sum'].sum()),
                'avg': float(grouped['mean'].mean())
            }
        }

    def distribution_analysis(self, df: pd.DataFrame, column: str) -> Dict[str, Any]:
        """
        执行分布分析
        
        分析指定列的数据分布特征，包括直方图数据。
        
        参数:
            df (pd.DataFrame): 要分析的数据框
            column (str): 要分析的列名
        
        返回:
            Dict[str, Any]: 包含以下键的字典：
                - column: 列名
                - count: 非空值数量
                - mean: 平均值
                - median: 中位数
                - std: 标准差
                - skewness: 偏度（分布不对称性）
                - kurtosis: 峰度（分布尖锐程度）
                - histogram: 直方图数据，包含 bins（频数）和 edges（边界）
        """
        # 移除空值
        data = df[column].dropna()

        return {
            'column': column,
            'count': int(len(data)),
            'mean': float(data.mean()),
            'median': float(data.median()),
            'std': float(data.std()),
            'skewness': float(data.skew()),  # 偏度：>0 右偏，<0 左偏
            'kurtosis': float(data.kurt()),  # 峰度：>0 比正态分布更尖，<0 更平
            'histogram': {
                'bins': np.histogram(data, bins=10)[0].tolist(),  # 每个区间的频数
                'edges': np.histogram(data, bins=10)[1].tolist()  # 区间边界
            }
        }

    def correlation_analysis(self, df: pd.DataFrame, columns: List[str] = None, method: str = 'pearson') -> Dict[str, Any]:
        """
        执行相关性分析
        
        计算指定列之间的相关系数矩阵，并识别强相关关系。
        
        参数:
            df (pd.DataFrame): 要分析的数据框
            columns (List[str], 可选): 要分析的列名列表，None 表示所有数值列
            method (str, 可选): 相关系数计算方法，可选值：
                - 'pearson': 皮尔逊相关系数（线性关系）
                - 'spearman': 斯皮尔曼相关系数（单调关系）
                - 'kendall': 肯德尔相关系数
        
        返回:
            Dict[str, Any]: 包含以下键的字典：
                - method: 使用的计算方法
                - matrix: 相关系数矩阵
                - strong_correlations: 强相关关系列表（相关系数绝对值 > 0.7）
        """
        # 如果没有指定列，则选择所有数值列
        columns = columns or df.select_dtypes(include=[np.number]).columns.tolist()
        corr_matrix = df[columns].corr(method=method)

        return {
            'method': method,
            'matrix': corr_matrix.to_dict(),
            # 找出强相关关系（相关系数绝对值 > 0.7）
            'strong_correlations': [
                {'x': i, 'y': j, 'correlation': float(v)}
                for i in corr_matrix.index
                for j in corr_matrix.columns
                if i != j and abs(corr_matrix.loc[i, j]) > 0.7
            ]
        }
