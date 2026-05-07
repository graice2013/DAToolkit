"""
Data Processing Core Modules
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
import hashlib
import json


@dataclass
class DataIssue:
    """Data quality issue"""
    issue_type: str
    column: str
    description: str
    count: int
    percentage: float


@dataclass
class CleaningReport:
    """Data cleaning report"""
    original_rows: int
    cleaned_rows: int
    removed_rows: int
    issues_fixed: List[str]
    transformations: List[str]


class DataLoader:
    """Data loader supporting multiple formats"""

    SUPPORTED_FORMATS = ['excel', 'csv', 'json', 'parquet']

    def load(self, file_path: str, file_type: str, **kwargs) -> pd.DataFrame:
        """Load data from file"""
        if file_type == 'excel':
            return self.load_excel(file_path, **kwargs)
        elif file_type == 'csv':
            return self.load_csv(file_path, **kwargs)
        elif file_type == 'json':
            return self.load_json(file_path, **kwargs)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def load_excel(self, file_path: str, sheet_name: int = 0, **kwargs) -> pd.DataFrame:
        """Load Excel file"""
        return pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)

    def load_csv(self, file_path: str, encoding: str = 'utf-8', **kwargs) -> pd.DataFrame:
        """Load CSV file"""
        return pd.read_csv(file_path, encoding=encoding, **kwargs)

    def load_json(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Load JSON file"""
        return pd.read_json(file_path, **kwargs)

    def get_column_info(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Get column information"""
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
        """Compute data hash for change detection"""
        content = df.to_json(orient='records')
        return hashlib.md5(content.encode()).hexdigest()


class DataCleaner:
    """Data cleaner with multiple strategies"""

    def detect_issues(self, df: pd.DataFrame) -> List[DataIssue]:
        """Detect data quality issues"""
        issues = []

        for col in df.columns:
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

            if df[col].dtype in ['int64', 'float64']:
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                outliers = ((df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)).sum()
                if outliers > 0:
                    issues.append(DataIssue(
                        issue_type='outliers',
                        column=col,
                        description=f'{outliers} outliers detected',
                        count=outliers,
                        percentage=outliers / len(df) * 100
                    ))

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
        """Handle missing values"""
        df = df.copy()

        for col in df.columns:
            if df[col].isna().any():
                if strategy == 'auto':
                    if df[col].dtype in ['int64', 'float64']:
                        df[col].fillna(df[col].median(), inplace=True)
                    else:
                        df[col].fillna(df[col].mode().iloc[0] if len(df[col].mode()) > 0 else 'Unknown', inplace=True)
                elif strategy == 'drop':
                    df.dropna(subset=[col], inplace=True)
                elif strategy == 'zero' and df[col].dtype in ['int64', 'float64']:
                    df[col].fillna(0, inplace=True)
                elif strategy == 'mean' and df[col].dtype in ['int64', 'float64']:
                    df[col].fillna(df[col].mean(), inplace=True)
                elif strategy == 'median' and df[col].dtype in ['int64', 'float64']:
                    df[col].fillna(df[col].median(), inplace=True)

        return df

    def remove_duplicates(self, df: pd.DataFrame, subset: List[str] = None) -> Tuple[pd.DataFrame, int]:
        """Remove duplicate rows"""
        original_count = len(df)
        df = df.drop_duplicates(subset=subset)
        removed_count = original_count - len(df)
        return df, removed_count

    def handle_outliers(self, df: pd.DataFrame, columns: List[str] = None, method: str = 'iqr') -> pd.DataFrame:
        """Handle outliers"""
        df = df.copy()
        columns = columns or df.select_dtypes(include=[np.number]).columns.tolist()

        for col in columns:
            if df[col].dtype in ['int64', 'float64']:
                if method == 'iqr':
                    q1 = df[col].quantile(0.25)
                    q3 = df[col].quantile(0.75)
                    iqr = q3 - q1
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
                elif method == 'zscore':
                    mean = df[col].mean()
                    std = df[col].std()
                    df = df[(df[col] - mean).abs() <= 3 * std]

        return df

    def standardize_formats(self, df: pd.DataFrame, rules: Dict[str, str] = None) -> pd.DataFrame:
        """Standardize data formats"""
        df = df.copy()
        rules = rules or {}

        for col, standard_type in rules.items():
            if col not in df.columns:
                continue

            if standard_type == 'lowercase':
                df[col] = df[col].astype(str).str.lower()
            elif standard_type == 'uppercase':
                df[col] = df[col].astype(str).str.upper()
            elif standard_type == 'strip':
                df[col] = df[col].astype(str).str.strip()
            elif standard_type == 'datetime':
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif standard_type == 'numeric':
                df[col] = pd.to_numeric(df[col], errors='coerce')

        return df

    def clean(self, df: pd.DataFrame, config: Dict[str, Any] = None) -> Tuple[pd.DataFrame, CleaningReport]:
        """Execute complete cleaning pipeline"""
        config = config or {}
        original_rows = len(df)

        transformations = []
        issues_fixed = []

        if config.get('remove_duplicates', True):
            df, removed = self.remove_duplicates(df)
            if removed > 0:
                transformations.append(f'Removed {removed} duplicate rows')

        if config.get('handle_missing', True):
            df = self.handle_missing_values(df, strategy=config.get('missing_strategy', 'auto'))
            issues_fixed.append('missing_values')

        if config.get('handle_outliers', False):
            df = self.handle_outliers(df, method=config.get('outlier_method', 'iqr'))
            transformations.append('Handled outliers')

        if config.get('standardize_formats'):
            df = self.standardize_formats(df, config['standardize_formats'])
            transformations.append('Standardized formats')

        report = CleaningReport(
            original_rows=original_rows,
            cleaned_rows=len(df),
            removed_rows=original_rows - len(df),
            issues_fixed=issues_fixed,
            transformations=transformations
        )

        return df, report


class StatisticsAnalyzer:
    """Statistical analysis module"""

    def descriptive_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate descriptive statistics"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        stats = {}
        for col in numeric_cols:
            stats[col] = {
                'count': int(df[col].count()),
                'mean': float(df[col].mean()),
                'std': float(df[col].std()),
                'min': float(df[col].min()),
                'q25': float(df[col].quantile(0.25)),
                'median': float(df[col].median()),
                'q75': float(df[col].quantile(0.75)),
                'max': float(df[col].max()),
                'sum': float(df[col].sum())
            }

        return {
            'numeric_columns': len(numeric_cols),
            'total_rows': len(df),
            'statistics': stats
        }

    def trend_analysis(self, df: pd.DataFrame, x: str, y: str, group_by: str = None) -> Dict[str, Any]:
        """Perform trend analysis"""
        if group_by:
            result = df.groupby([x, group_by])[y].sum().unstack()
        else:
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
                'trend': 'increasing' if result.iloc[-1] > result.iloc[0] else 'decreasing'
            }
        }

    def comparison_analysis(self, df: pd.DataFrame, dimensions: List[str], metric: str) -> Dict[str, Any]:
        """Perform comparison analysis"""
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
        """Perform distribution analysis"""
        data = df[column].dropna()

        return {
            'column': column,
            'count': int(len(data)),
            'mean': float(data.mean()),
            'median': float(data.median()),
            'std': float(data.std()),
            'skewness': float(data.skew()),
            'kurtosis': float(data.kurt()),
            'histogram': {
                'bins': np.histogram(data, bins=10)[0].tolist(),
                'edges': np.histogram(data, bins=10)[1].tolist()
            }
        }

    def correlation_analysis(self, df: pd.DataFrame, columns: List[str] = None, method: str = 'pearson') -> Dict[str, Any]:
        """Perform correlation analysis"""
        columns = columns or df.select_dtypes(include=[np.number]).columns.tolist()
        corr_matrix = df[columns].corr(method=method)

        return {
            'method': method,
            'matrix': corr_matrix.to_dict(),
            'strong_correlations': [
                {'x': i, 'y': j, 'correlation': float(v)}
                for i in corr_matrix.index
                for j in corr_matrix.columns
                if i != j and abs(corr_matrix.loc[i, j]) > 0.7
            ]
        }
