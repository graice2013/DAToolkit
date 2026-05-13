"""
数据准备服务模块（Data Preparation Service）

本模块提供了全面的数据准备能力，涵盖从数据清洗到指标定义的完整数据准备流程。
所有方法均为无状态的静态函数，不依赖数据库，直接对 pandas DataFrame 进行操作。

包含以下四个服务类：

1. DataCleaningService（数据清洗服务）：
    - 字符串清洗（clean_strings）：去空格、大小写转换、特殊字符移除、自定义替换
    - 类型转换（convert_types / auto_convert_types）：手动/自动类型推断与转换
    - 列名标准化（normalize_column_names）：大小写、分隔符、自定义映射
    - 数据验证（validate_data）：非空、唯一、范围、正则、枚举等规则验证
    - 列筛选（select_columns / filter_rows）：列选择/排除、条件行筛选

2. DataTransformationService（数据转换服务）：
    - 数学变换（math_transform）：对数、平方根、倒数、指数、Box-Cox 等
    - 列运算（column_arithmetic）：加减乘除、均值、最值等列间运算
    - 透视表（pivot_table / melt_table）：宽格式与长格式互转
    - 日期层级展开（expand_date_hierarchy）：年/季/月/周/日等时间维度展开

3. DataAggregationService（数据聚合服务）：
    - 分组聚合（group_aggregate）：按维度分组后计算多种统计量
    - 交叉表（crosstab）：生成列联表
    - 时间聚合（time_aggregate）：按日/周/月/季/年聚合时间序列
    - 层级汇总（hierarchical_summary）：多层级分组汇总

4. MetricDefinitionService（指标定义服务）：
    - 派生列（create_derived_column）：基于公式创建新列
    - 条件列（create_conditional_column）：基于条件逻辑创建新列
    - 时间序列指标（time_series_metrics）：同比、环比、累计、移动平均
    - 排名与标准化（rank_column / standardize_column）：排名、Z-score、Min-Max
    - 指标模板（apply_metric_template）：预定义业务指标模板（利润率、增长率等）

依赖：
    - pandas 用于数据处理
    - numpy 用于数值计算
    - scipy.stats 用于 Box-Cox 变换
    - re 用于正则表达式匹配
"""

from typing import Optional, List, Dict, Any, Union, Callable
import pandas as pd
import numpy as np
from datetime import datetime
import re
import warnings


class DataCleaningService:
    """
    数据清洗服务类

    提供数据清洗相关的静态方法集合，包括字符串清洗、类型转换、
    列名标准化、数据验证和行列筛选等功能。
    """

    # ==================== 1. String Cleaning ====================

    @staticmethod
    def clean_strings(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        strip: bool = True,
        lowercase: bool = False,
        uppercase: bool = False,
        remove_special: bool = False,
        replace_spaces: bool = False,
        custom_replacements: Optional[Dict[str, str]] = None,
    ) -> dict:
        """
        Clean string columns with various transformations.

        Args:
            df: Input DataFrame.
            columns: Columns to clean (None = all string columns).
            strip: Remove leading/trailing whitespace.
            lowercase: Convert to lowercase.
            uppercase: Convert to uppercase.
            remove_special: Remove special characters (keep alphanumeric, spaces, Chinese).
            replace_spaces: Replace multiple spaces with single space.
            custom_replacements: Dict of {pattern: replacement} for custom replacements.

        Returns:
            dict with cleaned data and change summary.
        """
        result_df = df.copy()

        if columns is None:
            columns = result_df.select_dtypes(include=['object', 'string']).columns.tolist()
        else:
            columns = [c for c in columns if c in df.columns]

        changes = {}
        for col in columns:
            before_sample = result_df[col].dropna().head(5).tolist()
            series = result_df[col].astype(str)

            if strip:
                series = series.str.strip()
            if lowercase:
                series = series.str.lower()
            if uppercase:
                series = series.str.upper()
            if remove_special:
                series = series.str.replace(r'[^\w\s\u4e00-\u9fff]', '', regex=True)
            if replace_spaces:
                series = series.str.replace(r'\s+', ' ', regex=True)
            if custom_replacements:
                for pattern, replacement in custom_replacements.items():
                    series = series.str.replace(pattern, replacement, regex=False)

            result_df[col] = series
            after_sample = result_df[col].dropna().head(5).tolist()
            changes[col] = {"before_sample": before_sample, "after_sample": after_sample}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "changes": changes,
        }

    # ==================== 2. 类型转换 ====================

    @staticmethod
    def convert_types(
        df: pd.DataFrame,
        conversions: Dict[str, str],
        errors: str = "coerce",
        date_format: Optional[str] = None,
    ) -> dict:
        """
        Convert column data types.

        Args:
            df: Input DataFrame.
            conversions: Dict of {column_name: target_type}.
                         Supported types: int, float, str, bool, datetime, category.
            errors: How to handle conversion errors: 'coerce' (NaN), 'raise' (error), 'ignore'.
            date_format: Format string for datetime conversion (e.g., '%Y-%m-%d').

        Returns:
            dict with converted data and type summary.
        """
        result_df = df.copy()
        type_changes = {}

        for col, target_type in conversions.items():
            if col not in result_df.columns:
                continue

            old_type = str(result_df[col].dtype)

            try:
                if target_type == "int":
                    result_df[col] = pd.to_numeric(result_df[col], errors=errors).astype('Int64')
                elif target_type == "float":
                    result_df[col] = pd.to_numeric(result_df[col], errors=errors)
                elif target_type == "str":
                    result_df[col] = result_df[col].astype(str)
                elif target_type == "bool":
                    result_df[col] = result_df[col].astype(bool)
                elif target_type == "datetime":
                    result_df[col] = pd.to_datetime(result_df[col], errors=errors, format=date_format)
                elif target_type == "category":
                    result_df[col] = result_df[col].astype('category')
                else:
                    continue

                type_changes[col] = {"from": old_type, "to": str(result_df[col].dtype)}
            except Exception as e:
                type_changes[col] = {"from": old_type, "to": old_type, "error": str(e)}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "type_changes": type_changes,
        }

    @staticmethod
    def auto_convert_types(
        df: pd.DataFrame,
        infer_datetime: bool = True,
        infer_numeric: bool = True,
        infer_categorical: bool = True,
        categorical_threshold: float = 0.05,
    ) -> dict:
        """
        Automatically infer and convert column types.

        Args:
            df: Input DataFrame.
            infer_datetime: Try to convert string columns to datetime.
            infer_numeric: Try to convert string columns to numeric.
            infer_categorical: Convert low-cardinality strings to category.
            categorical_threshold: Max unique ratio for categorical conversion.

        Returns:
            dict with converted data and inference summary.
        """
        result_df = df.copy()
        conversions = {}

        for col in result_df.columns:
            original = result_df[col]
            original_type = str(original.dtype)

            # Skip already typed columns
            if original_type not in ['object', 'string']:
                continue

            # Try numeric
            if infer_numeric:
                numeric = pd.to_numeric(original, errors='coerce')
                if numeric.notna().sum() > original.notna().sum() * 0.9:
                    result_df[col] = numeric
                    conversions[col] = {"from": original_type, "to": str(result_df[col].dtype), "method": "numeric"}
                    continue

            # Try datetime
            if infer_datetime:
                try:
                    dt = pd.to_datetime(original, errors='coerce')
                    if dt.notna().sum() > original.notna().sum() * 0.9:
                        result_df[col] = dt
                        conversions[col] = {"from": original_type, "to": str(result_df[col].dtype), "method": "datetime"}
                        continue
                except Exception:
                    pass

            # Try categorical
            if infer_categorical:
                unique_ratio = original.nunique() / len(original) if len(original) > 0 else 1
                if unique_ratio < categorical_threshold:
                    result_df[col] = original.astype('category')
                    conversions[col] = {"from": original_type, "to": "category", "method": "categorical"}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "conversions": conversions,
        }

    # ==================== 3. Column Name Normalization ====================

    @staticmethod
    def normalize_column_names(
        df: pd.DataFrame,
        case: str = "lower",
        separator: str = "_",
        remove_special: bool = True,
        custom_mapping: Optional[Dict[str, str]] = None,
    ) -> dict:
        """
        Normalize column names.

        Args:
            df: Input DataFrame.
            case: 'lower', 'upper', or 'keep'.
            separator: Separator for spaces/special chars.
            remove_special: Remove special characters from column names.
            custom_mapping: Dict of {old_name: new_name} for custom renaming.

        Returns:
            dict with renamed columns and mapping.
        """
        result_df = df.copy()
        old_names = result_df.columns.tolist()
        new_names = []

        for name in old_names:
            new_name = str(name)

            # Custom mapping first
            if custom_mapping and name in custom_mapping:
                new_name = custom_mapping[name]
            else:
                # Remove special characters
                if remove_special:
                    new_name = re.sub(r'[^\w\u4e00-\u9fff]', ' ', new_name)

                # Replace spaces with separator
                new_name = re.sub(r'\s+', separator, new_name.strip())

                # Case conversion
                if case == "lower":
                    new_name = new_name.lower()
                elif case == "upper":
                    new_name = new_name.upper()

            new_names.append(new_name)

        result_df.columns = new_names
        mapping = dict(zip(old_names, new_names))

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "column_mapping": mapping,
        }

    # ==================== 4. Data Validation ====================

    @staticmethod
    def validate_data(
        df: pd.DataFrame,
        rules: List[Dict[str, Any]],
    ) -> dict:
        """
        Validate data against rules.

        Each rule dict should have:
            - column: Column name
            - rule: 'not_null', 'unique', 'range', 'regex', 'in_list', 'min_length', 'max_length'
            - params: Rule-specific parameters

        Returns:
            dict with validation results per rule.
        """
        results = []
        total_violations = 0

        for rule in rules:
            col = rule.get("column")
            rule_type = rule.get("rule")
            params = rule.get("params", {})

            if col not in df.columns:
                results.append({"column": col, "rule": rule_type, "status": "error", "message": "Column not found"})
                continue

            series = df[col]
            violations = 0
            message = ""

            if rule_type == "not_null":
                violations = int(series.isnull().sum())
                message = f"Found {violations} null values"

            elif rule_type == "unique":
                duplicates = series.duplicated().sum()
                violations = int(duplicates)
                message = f"Found {violations} duplicate values"

            elif rule_type == "range":
                min_val = params.get("min")
                max_val = params.get("max")
                mask = pd.Series([True] * len(series))
                if min_val is not None:
                    mask &= series < min_val
                if max_val is not None:
                    mask |= series > max_val
                violations = int(mask.sum())
                message = f"Found {violations} values outside range [{min_val}, {max_val}]"

            elif rule_type == "regex":
                pattern = params.get("pattern", ".*")
                valid = series.astype(str).str.match(pattern, na=False)
                violations = int((~valid).sum())
                message = f"Found {violations} values not matching pattern"

            elif rule_type == "in_list":
                allowed = params.get("values", [])
                violations = int((~series.isin(allowed)).sum())
                message = f"Found {violations} values not in allowed list"

            elif rule_type == "min_length":
                min_len = params.get("value", 0)
                violations = int((series.astype(str).str.len() < min_len).sum())
                message = f"Found {violations} values shorter than {min_len}"

            elif rule_type == "max_length":
                max_len = params.get("value", float('inf'))
                violations = int((series.astype(str).str.len() > max_len).sum())
                message = f"Found {violations} values longer than {max_len}"

            else:
                results.append({"column": col, "rule": rule_type, "status": "error", "message": "Unknown rule type"})
                continue

            total_violations += violations
            results.append({
                "column": col,
                "rule": rule_type,
                "status": "pass" if violations == 0 else "fail",
                "violations": violations,
                "message": message,
            })

        return {
            "total_rules": len(rules),
            "total_violations": total_violations,
            "passed": total_violations == 0,
            "results": results,
        }

    # ==================== 5. 列筛选 ====================

    @staticmethod
    def select_columns(
        df: pd.DataFrame,
        columns: List[str],
        mode: str = "keep",
    ) -> dict:
        """
        Select or exclude columns.

        Args:
            df: Input DataFrame.
            columns: Column names to keep or exclude.
            mode: 'keep' (retain only specified) or 'exclude' (remove specified).

        Returns:
            dict with filtered data.
        """
        if mode == "keep":
            result_df = df[[c for c in columns if c in df.columns]]
        elif mode == "exclude":
            result_df = df.drop(columns=[c for c in columns if c in df.columns])
        else:
            return {"error": f"Unknown mode: {mode}. Use 'keep' or 'exclude'."}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "mode": mode,
            "affected_columns": columns,
        }

    @staticmethod
    def filter_rows(
        df: pd.DataFrame,
        conditions: List[Dict[str, Any]],
        mode: str = "and",
    ) -> dict:
        """
        Filter rows by conditions.

        Each condition dict should have:
            - column: Column name
            - operator: 'eq', 'ne', 'gt', 'gte', 'lt', 'lte', 'in', 'not_in', 'contains', 'starts_with', 'ends_with', 'is_null', 'not_null'
            - value: Comparison value

        Args:
            df: Input DataFrame.
            conditions: List of condition dicts.
            mode: 'and' (all conditions) or 'or' (any condition).

        Returns:
            dict with filtered data.
        """
        masks = []

        for cond in conditions:
            col = cond.get("column")
            op = cond.get("operator")
            val = cond.get("value")

            if col not in df.columns:
                continue

            series = df[col]

            if op == "eq":
                masks.append(series == val)
            elif op == "ne":
                masks.append(series != val)
            elif op == "gt":
                masks.append(series > val)
            elif op == "gte":
                masks.append(series >= val)
            elif op == "lt":
                masks.append(series < val)
            elif op == "lte":
                masks.append(series <= val)
            elif op == "in":
                masks.append(series.isin(val if isinstance(val, list) else [val]))
            elif op == "not_in":
                masks.append(~series.isin(val if isinstance(val, list) else [val]))
            elif op == "contains":
                masks.append(series.astype(str).str.contains(str(val), na=False, case=False))
            elif op == "starts_with":
                masks.append(series.astype(str).str.startswith(str(val), na=False))
            elif op == "ends_with":
                masks.append(series.astype(str).str.endswith(str(val), na=False))
            elif op == "is_null":
                masks.append(series.isnull())
            elif op == "not_null":
                masks.append(series.notnull())

        if not masks:
            return {
                "data": df.to_dict(orient="records"),
                "columns": df.columns.tolist(),
                "shape": list(df.shape),
                "rows_before": len(df),
                "rows_after": len(df),
                "rows_filtered": 0,
            }

        if mode == "and":
            combined_mask = pd.concat(masks, axis=1).all(axis=1)
        else:
            combined_mask = pd.concat(masks, axis=1).any(axis=1)

        result_df = df[combined_mask]

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "rows_before": len(df),
            "rows_after": len(result_df),
            "rows_filtered": len(df) - len(result_df),
        }


class DataTransformationService:
    """
    数据转换服务类

    提供数据转换相关的静态方法集合，包括数学变换、列运算、
    透视表/逆透视和日期层级展开等功能。
    """

    # ==================== 1. Math Transforms ====================

    @staticmethod
    def math_transform(
        df: pd.DataFrame,
        columns: List[str],
        transform: str = "log",
        base: float = np.e,
        add_constant: float = 0,
    ) -> dict:
        """
        Apply mathematical transformations to numeric columns.

        Args:
            df: Input DataFrame.
            columns: Columns to transform.
            transform: 'log', 'log10', 'log2', 'sqrt', 'reciprocal', 'square', 'cube', 'exp', 'abs', 'negate', 'boxcox'.
            base: Base for log transform.
            add_constant: Value to add before transform (for log of non-positive values).

        Returns:
            dict with transformed data.
        """
        result_df = df.copy()
        transforms_applied = {}

        for col in columns:
            if col not in result_df.columns:
                continue
            if not pd.api.types.is_numeric_dtype(result_df[col]):
                continue

            series = result_df[col] + add_constant

            if transform == "log":
                result_df[f"{col}_log"] = np.log(series.replace(0, np.nan))
            elif transform == "log10":
                result_df[f"{col}_log10"] = np.log10(series.replace(0, np.nan))
            elif transform == "log2":
                result_df[f"{col}_log2"] = np.log2(series.replace(0, np.nan))
            elif transform == "sqrt":
                result_df[f"{col}_sqrt"] = np.sqrt(series)
            elif transform == "reciprocal":
                result_df[f"{col}_reciprocal"] = 1 / series.replace(0, np.nan)
            elif transform == "square":
                result_df[f"{col}_square"] = series ** 2
            elif transform == "cube":
                result_df[f"{col}_cube"] = series ** 3
            elif transform == "exp":
                result_df[f"{col}_exp"] = np.exp(result_df[col])
            elif transform == "abs":
                result_df[f"{col}_abs"] = np.abs(result_df[col])
            elif transform == "negate":
                result_df[f"{col}_neg"] = -result_df[col]
            elif transform == "boxcox":
                from scipy import stats
                positive = series[series > 0]
                if len(positive) > 0:
                    transformed, _ = stats.boxcox(positive)
                    result_df[f"{col}_boxcox"] = np.nan
                    result_df.loc[series > 0, f"{col}_boxcox"] = transformed
            else:
                return {"error": f"Unknown transform: {transform}"}

            transforms_applied[col] = {"transform": transform, "new_column": f"{col}_{transform}"}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "transforms": transforms_applied,
        }

    # ==================== 2. 列运算 ====================

    @staticmethod
    def column_arithmetic(
        df: pd.DataFrame,
        operation: str,
        columns: List[str],
        new_column: str,
        constant: Optional[float] = None,
    ) -> dict:
        """
        Perform arithmetic operations between columns or with a constant.

        Args:
            df: Input DataFrame.
            operation: 'add', 'subtract', 'multiply', 'divide', 'mean', 'min', 'max'.
            columns: Columns to operate on (for multi-column ops).
            new_column: Name of the result column.
            constant: Constant value for single-column operations.

        Returns:
            dict with result data.
        """
        result_df = df.copy()

        if operation == "add":
            if constant is not None:
                result_df[new_column] = result_df[columns[0]] + constant
            else:
                result_df[new_column] = result_df[columns].sum(axis=1)
        elif operation == "subtract":
            if len(columns) >= 2:
                result_df[new_column] = result_df[columns[0]] - result_df[columns[1]]
            elif constant is not None:
                result_df[new_column] = result_df[columns[0]] - constant
        elif operation == "multiply":
            if constant is not None:
                result_df[new_column] = result_df[columns[0]] * constant
            else:
                result_df[new_column] = result_df[columns].prod(axis=1)
        elif operation == "divide":
            if len(columns) >= 2:
                result_df[new_column] = result_df[columns[0]] / result_df[columns[1]].replace(0, np.nan)
            elif constant is not None and constant != 0:
                result_df[new_column] = result_df[columns[0]] / constant
        elif operation == "mean":
            result_df[new_column] = result_df[columns].mean(axis=1)
        elif operation == "min":
            result_df[new_column] = result_df[columns].min(axis=1)
        elif operation == "max":
            result_df[new_column] = result_df[columns].max(axis=1)
        else:
            return {"error": f"Unknown operation: {operation}"}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "new_column": new_column,
            "operation": operation,
        }

    # ==================== 3. Pivot / Melt ====================

    @staticmethod
    def pivot_table(
        df: pd.DataFrame,
        index: List[str],
        columns: str,
        values: str,
        aggfunc: str = "sum",
        fill_value: Optional[float] = None,
    ) -> dict:
        """
        Create a pivot table (wide format).

        Args:
            df: Input DataFrame.
            index: Columns to use as row index.
            columns: Column to use as column headers.
            values: Column to aggregate.
            aggfunc: Aggregation function: sum, mean, count, min, max, std, var.
            fill_value: Value to fill missing cells.

        Returns:
            dict with pivoted data.
        """
        agg_funcs = {
            "sum": "sum", "mean": "mean", "count": "count",
            "min": "min", "max": "max", "std": "std", "var": "var",
        }

        if aggfunc not in agg_funcs:
            return {"error": f"Unknown aggfunc: {aggfunc}"}

        try:
            pivoted = df.pivot_table(
                index=index,
                columns=columns,
                values=values,
                aggfunc=agg_funcs[aggfunc],
                fill_value=fill_value,
            )
            result_df = pivoted.reset_index()
            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "pivot_config": {"index": index, "columns": columns, "values": values, "aggfunc": aggfunc},
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def melt_table(
        df: pd.DataFrame,
        id_vars: List[str],
        value_vars: Optional[List[str]] = None,
        var_name: str = "variable",
        value_name: str = "value",
    ) -> dict:
        """
        Melt a DataFrame from wide to long format.

        Args:
            df: Input DataFrame.
            id_vars: Columns to keep as identifiers.
            value_vars: Columns to unpivot (None = all non-id columns).
            var_name: Name for the variable column.
            value_name: Name for the value column.

        Returns:
            dict with melted data.
        """
        try:
            melted = df.melt(
                id_vars=id_vars,
                value_vars=value_vars,
                var_name=var_name,
                value_name=value_name,
            )
            return {
                "data": melted.to_dict(orient="records"),
                "columns": melted.columns.tolist(),
                "shape": list(melted.shape),
                "melt_config": {"id_vars": id_vars, "var_name": var_name, "value_name": value_name},
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 4. 日期层级展开 ====================

    @staticmethod
    def expand_date_hierarchy(
        df: pd.DataFrame,
        date_column: str,
        hierarchies: Optional[List[str]] = None,
    ) -> dict:
        """
        Expand date column into hierarchical time dimensions.

        Args:
            df: Input DataFrame.
            date_column: Name of the date/datetime column.
            hierarchies: List of hierarchies to create:
                        'year', 'quarter', 'month', 'week', 'day', 'weekday',
                        'year_month', 'year_quarter', 'year_week', 'hour', 'minute'.

        Returns:
            dict with expanded columns.
        """
        if date_column not in df.columns:
            return {"error": f"Column '{date_column}' not found"}

        result_df = df.copy()
        dt_series = pd.to_datetime(result_df[date_column], errors='coerce')

        if hierarchies is None:
            hierarchies = ['year', 'quarter', 'month', 'week', 'day', 'weekday',
                          'year_month', 'year_quarter', 'year_week']

        new_columns = []

        for h in hierarchies:
            if h == 'year':
                result_df[f'{date_column}_year'] = dt_series.dt.year
            elif h == 'quarter':
                result_df[f'{date_column}_quarter'] = dt_series.dt.quarter
            elif h == 'month':
                result_df[f'{date_column}_month'] = dt_series.dt.month
            elif h == 'week':
                result_df[f'{date_column}_week'] = dt_series.dt.isocalendar().week.astype(int)
            elif h == 'day':
                result_df[f'{date_column}_day'] = dt_series.dt.day
            elif h == 'weekday':
                result_df[f'{date_column}_weekday'] = dt_series.dt.dayofweek + 1  # 1=Monday
            elif h == 'year_month':
                result_df[f'{date_column}_year_month'] = dt_series.dt.strftime('%Y-%m')
            elif h == 'year_quarter':
                result_df[f'{date_column}_year_quarter'] = (
                    dt_series.dt.year.astype(str) + '-Q' + dt_series.dt.quarter.astype(str)
                )
            elif h == 'year_week':
                result_df[f'{date_column}_year_week'] = (
                    dt_series.dt.strftime('%Y-W') +
                    dt_series.dt.isocalendar().week.astype(str).str.zfill(2)
                )
            elif h == 'hour':
                result_df[f'{date_column}_hour'] = dt_series.dt.hour
            elif h == 'minute':
                result_df[f'{date_column}_minute'] = dt_series.dt.minute
            else:
                continue
            new_columns.append(f'{date_column}_{h}')

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "new_columns": new_columns,
            "hierarchies": hierarchies,
        }


class DataAggregationService:
    """
    数据聚合服务类

    提供数据聚合相关的静态方法集合，包括分组聚合、交叉表、
    时间聚合和层级汇总等功能。
    """

    # ==================== 1. Group Aggregation ====================

    @staticmethod
    def group_aggregate(
        df: pd.DataFrame,
        group_by: List[str],
        aggregations: Dict[str, List[str]],
    ) -> dict:
        """
        Aggregate data by groups.

        Args:
            df: Input DataFrame.
            group_by: Columns to group by.
            aggregations: Dict of {column: [agg_func1, agg_func2, ...]}.
                          Supported: sum, mean, median, min, max, std, var, count, nunique, first, last.

        Returns:
            dict with aggregated data.
        """
        agg_funcs = {
            "sum": "sum", "mean": "mean", "median": "median",
            "min": "min", "max": "max", "std": "std", "var": "var",
            "count": "count", "nunique": "nunique", "first": "first", "last": "last",
        }

        # Build aggregation dict
        agg_dict = {}
        for col, funcs in aggregations.items():
            if col not in df.columns:
                continue
            for f in funcs:
                if f in agg_funcs:
                    agg_dict[col] = agg_dict.get(col, []) + [agg_funcs[f]]

        if not agg_dict:
            return {"error": "No valid aggregations specified"}

        try:
            grouped = df.groupby(group_by, as_index=False).agg(agg_dict)
            # Flatten column names
            grouped.columns = [
                '_'.join(filter(None, col)) if isinstance(col, tuple) else col
                for col in grouped.columns
            ]
            return {
                "data": grouped.to_dict(orient="records"),
                "columns": grouped.columns.tolist(),
                "shape": list(grouped.shape),
                "group_by": group_by,
                "aggregations": aggregations,
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 2. 交叉表 ====================

    @staticmethod
    def crosstab(
        df: pd.DataFrame,
        index: str,
        columns: str,
        values: Optional[str] = None,
        aggfunc: str = "count",
        margins: bool = False,
        normalize: Optional[str] = None,
    ) -> dict:
        """
        Create a cross-tabulation (contingency table).

        Args:
            df: Input DataFrame.
            index: Column for row index.
            columns: Column for column headers.
            values: Column to aggregate (None = count).
            aggfunc: Aggregation function.
            margins: Add row/column totals.
            normalize: Normalize by 'index', 'columns', or 'all'.

        Returns:
            dict with crosstab data.
        """
        try:
            # Build kwargs for pd.crosstab
            crosstab_kwargs = {
                "index": df[index],
                "columns": df[columns],
                "margins": margins,
            }

            if values:
                crosstab_kwargs["values"] = df[values]
                crosstab_kwargs["aggfunc"] = aggfunc

            if normalize:
                crosstab_kwargs["normalize"] = normalize

            ct = pd.crosstab(**crosstab_kwargs)
            result_df = ct.reset_index()
            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "crosstab_config": {"index": index, "columns": columns, "values": values, "aggfunc": aggfunc},
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 3. Time Aggregation ====================

    @staticmethod
    def time_aggregate(
        df: pd.DataFrame,
        date_column: str,
        value_column: str,
        freq: str = "M",
        aggfunc: str = "sum",
    ) -> dict:
        """
        Aggregate data by time period.

        Args:
            df: Input DataFrame.
            date_column: Name of the datetime column.
            value_column: Column to aggregate.
            freq: Frequency: 'D' (day), 'W' (week), 'M' (month), 'Q' (quarter), 'Y' (year).
            aggfunc: Aggregation function: sum, mean, count, min, max.

        Returns:
            dict with time-aggregated data.
        """
        if date_column not in df.columns:
            return {"error": f"Column '{date_column}' not found"}

        result_df = df.copy()
        result_df['_temp_date'] = pd.to_datetime(result_df[date_column], errors='coerce')

        agg_funcs = {"sum": "sum", "mean": "mean", "count": "count", "min": "min", "max": "max"}
        if aggfunc not in agg_funcs:
            return {"error": f"Unknown aggfunc: {aggfunc}"}

        try:
            result_df.set_index('_temp_date', inplace=True)
            aggregated = result_df[[value_column]].resample(freq).agg(agg_funcs[aggfunc])
            aggregated = aggregated.dropna().reset_index()
            aggregated.columns = [date_column, value_column]

            return {
                "data": aggregated.to_dict(orient="records"),
                "columns": aggregated.columns.tolist(),
                "shape": list(aggregated.shape),
                "frequency": freq,
                "aggfunc": aggfunc,
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 4. 层级汇总 ====================

    @staticmethod
    def hierarchical_summary(
        df: pd.DataFrame,
        hierarchy: List[str],
        value_column: str,
        aggfunc: str = "sum",
    ) -> dict:
        """
        Generate hierarchical summary with subtotals at each level.

        Args:
            df: Input DataFrame.
            hierarchy: List of columns defining the hierarchy (from highest to lowest level).
            value_column: Column to aggregate.
            aggfunc: Aggregation function.

        Returns:
            dict with hierarchical summary data.
        """
        agg_funcs = {"sum": "sum", "mean": "mean", "count": "count", "min": "min", "max": "max"}
        if aggfunc not in agg_funcs:
            return {"error": f"Unknown aggfunc: {aggfunc}"}

        results = []

        # Generate summary at each hierarchy level
        for i in range(len(hierarchy)):
            level_cols = hierarchy[:i + 1]
            grouped = df.groupby(level_cols)[value_column].agg(agg_funcs[aggfunc]).reset_index()
            grouped['_level'] = i + 1
            grouped['_hierarchy_path'] = grouped[level_cols].astype(str).agg(' > '.join, axis=1)
            results.append(grouped)

        # Combine all levels
        combined = pd.concat(results, ignore_index=True)

        return {
            "data": combined.to_dict(orient="records"),
            "columns": combined.columns.tolist(),
            "shape": list(combined.shape),
            "hierarchy": hierarchy,
            "aggfunc": aggfunc,
        }


class MetricDefinitionService:
    """
    指标定义服务类

    提供指标定义相关的静态方法集合，包括派生列创建、条件列、
    时间序列指标计算、排名标准化和预定义指标模板等功能。
    """

    # ==================== 1. Derived Columns ====================

    @staticmethod
    def create_derived_column(
        df: pd.DataFrame,
        new_column: str,
        formula: str,
        column_mapping: Optional[Dict[str, str]] = None,
    ) -> dict:
        """
        Create a derived column using a formula expression.

        Args:
            df: Input DataFrame.
            new_column: Name of the new column.
            formula: Formula string (e.g., "col_a / col_b * 100").
                     Supports: +, -, *, /, **, //, %, and numpy functions.
            column_mapping: Optional mapping of formula variables to DataFrame columns.

        Returns:
            dict with derived column added.
        """
        result_df = df.copy()

        # Build evaluation context
        context = {"np": np}
        if column_mapping:
            for var, col in column_mapping.items():
                context[var] = result_df[col].values
        else:
            # Use column names directly
            for col in result_df.columns:
                if col.isidentifier():
                    context[col] = result_df[col].values

        try:
            result_df[new_column] = eval(formula, {"__builtins__": {}}, context)
            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "new_column": new_column,
                "formula": formula,
            }
        except Exception as e:
            return {"error": f"Formula evaluation error: {str(e)}"}

    @staticmethod
    def create_conditional_column(
        df: pd.DataFrame,
        new_column: str,
        conditions: List[Dict[str, Any]],
        default_value: Any = None,
    ) -> dict:
        """
        Create a column based on conditional logic.

        Each condition dict should have:
            - condition: Boolean expression or column/operator/value dict
            - value: Value to assign when condition is true

        Args:
            df: Input DataFrame.
            new_column: Name of the new column.
            conditions: List of condition dicts (evaluated in order).
            default_value: Value for rows not matching any condition.

        Returns:
            dict with conditional column added.
        """
        result_df = df.copy()
        result_df[new_column] = default_value

        for cond in conditions:
            cond_expr = cond.get("condition")
            value = cond.get("value")

            if isinstance(cond_expr, dict):
                # Structured condition
                col = cond_expr.get("column")
                op = cond_expr.get("operator")
                val = cond_expr.get("value")

                if op == "eq":
                    mask = result_df[col] == val
                elif op == "ne":
                    mask = result_df[col] != val
                elif op == "gt":
                    mask = result_df[col] > val
                elif op == "gte":
                    mask = result_df[col] >= val
                elif op == "lt":
                    mask = result_df[col] < val
                elif op == "lte":
                    mask = result_df[col] <= val
                elif op == "in":
                    mask = result_df[col].isin(val if isinstance(val, list) else [val])
                elif op == "contains":
                    mask = result_df[col].astype(str).str.contains(str(val), na=False)
                else:
                    continue
            else:
                # String expression
                context = {col: result_df[col] for col in result_df.columns if col.isidentifier()}
                context["np"] = np
                try:
                    mask = eval(str(cond_expr), {"__builtins__": {}}, context)
                except Exception:
                    continue

            result_df.loc[mask, new_column] = value

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "new_column": new_column,
            "conditions_count": len(conditions),
        }

    # ==================== 2. 时间序列指标 ====================

    @staticmethod
    def time_series_metrics(
        df: pd.DataFrame,
        date_column: str,
        value_column: str,
        metrics: Optional[List[str]] = None,
        group_by: Optional[List[str]] = None,
    ) -> dict:
        """
        Calculate time series metrics: YoY, MoM, cumulative, moving average.

        Args:
            df: Input DataFrame.
            date_column: Name of the datetime column.
            value_column: Column to calculate metrics on.
            metrics: List of metrics to calculate:
                     'yoy' (year-over-year), 'mom' (month-over-month),
                     'cumsum' (cumulative sum), 'ma_N' (N-period moving average).
            group_by: Columns to group by before calculating metrics.

        Returns:
            dict with time series metrics added.
        """
        if date_column not in df.columns:
            return {"error": f"Column '{date_column}' not found"}

        result_df = df.copy()
        result_df['_temp_date'] = pd.to_datetime(result_df[date_column], errors='coerce')
        result_df = result_df.sort_values('_temp_date')

        if metrics is None:
            metrics = ['yoy', 'mom', 'cumsum', 'ma_3']

        new_columns = []

        if group_by:
            for grp in result_df[group_by].unique():
                mask = result_df[group_by[0]] == grp if len(group_by) == 1 else result_df[group_by].apply(tuple, axis=1) == grp
                for m in metrics:
                    if m == 'yoy':
                        col_name = f'{value_column}_yoy'
                        result_df.loc[mask, col_name] = (
                            result_df.loc[mask, value_column].pct_change(12) * 100
                        )
                    elif m == 'mom':
                        col_name = f'{value_column}_mom'
                        result_df.loc[mask, col_name] = (
                            result_df.loc[mask, value_column].pct_change() * 100
                        )
                    elif m == 'cumsum':
                        col_name = f'{value_column}_cumsum'
                        result_df.loc[mask, col_name] = result_df.loc[mask, value_column].cumsum()
                    elif m.startswith('ma_'):
                        window = int(m.split('_')[1])
                        col_name = f'{value_column}_ma{window}'
                        result_df.loc[mask, col_name] = (
                            result_df.loc[mask, value_column].rolling(window=window).mean()
                        )
                    new_columns.append(col_name)
        else:
            for m in metrics:
                if m == 'yoy':
                    col_name = f'{value_column}_yoy'
                    result_df[col_name] = result_df[value_column].pct_change(12) * 100
                elif m == 'mom':
                    col_name = f'{value_column}_mom'
                    result_df[col_name] = result_df[value_column].pct_change() * 100
                elif m == 'cumsum':
                    col_name = f'{value_column}_cumsum'
                    result_df[col_name] = result_df[value_column].cumsum()
                elif m.startswith('ma_'):
                    window = int(m.split('_')[1])
                    col_name = f'{value_column}_ma{window}'
                    result_df[col_name] = result_df[value_column].rolling(window=window).mean()
                new_columns.append(col_name)

        result_df = result_df.drop(columns=['_temp_date'])

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "new_columns": list(set(new_columns)),
            "metrics": metrics,
        }

    # ==================== 3. Ranking & Standardization ====================

    @staticmethod
    def rank_column(
        df: pd.DataFrame,
        column: str,
        method: str = "average",
        ascending: bool = True,
        group_by: Optional[List[str]] = None,
        pct: bool = False,
    ) -> dict:
        """
        Calculate rank for a column.

        Args:
            df: Input DataFrame.
            column: Column to rank.
            method: Ranking method: 'average', 'min', 'max', 'dense', 'ordinal'.
            ascending: Rank in ascending order.
            group_by: Columns to group by for group-wise ranking.
            pct: Return percentile rank instead of rank.

        Returns:
            dict with rank column added.
        """
        if column not in df.columns:
            return {"error": f"Column '{column}' not found"}

        result_df = df.copy()
        new_col = f'{column}_rank' if not pct else f'{column}_pct_rank'

        if group_by:
            result_df[new_col] = result_df.groupby(group_by)[column].transform(
                lambda x: x.rank(method=method, ascending=ascending, pct=pct)
            )
        else:
            result_df[new_col] = result_df[column].rank(method=method, ascending=ascending, pct=pct)

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "new_column": new_col,
            "method": method,
            "pct": pct,
        }

    @staticmethod
    def standardize_column(
        df: pd.DataFrame,
        column: str,
        method: str = "zscore",
        group_by: Optional[List[str]] = None,
    ) -> dict:
        """
        Standardize a column.

        Args:
            df: Input DataFrame.
            column: Column to standardize.
            method: 'zscore' (mean=0, std=1) or 'minmax' (0-1 range).
            group_by: Columns to group by for group-wise standardization.

        Returns:
            dict with standardized column added.
        """
        if column not in df.columns:
            return {"error": f"Column '{column}' not found"}

        result_df = df.copy()
        new_col = f'{column}_{method}'

        if method == "zscore":
            if group_by:
                result_df[new_col] = result_df.groupby(group_by)[column].transform(
                    lambda x: (x - x.mean()) / x.std() if x.std() != 0 else 0
                )
            else:
                mean = result_df[column].mean()
                std = result_df[column].std()
                result_df[new_col] = (result_df[column] - mean) / std if std != 0 else 0
        elif method == "minmax":
            if group_by:
                result_df[new_col] = result_df.groupby(group_by)[column].transform(
                    lambda x: (x - x.min()) / (x.max() - x.min()) if x.max() != x.min() else 0.5
                )
            else:
                min_val = result_df[column].min()
                max_val = result_df[column].max()
                result_df[new_col] = (result_df[column] - min_val) / (max_val - min_val) if max_val != min_val else 0.5
        else:
            return {"error": f"Unknown method: {method}"}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "new_column": new_col,
            "method": method,
        }

    # ==================== 4. 指标模板 ====================

    # Predefined metric templates
    METRIC_TEMPLATES = {
        "profit_margin": {
            "name": "利润率",
            "formula": "profit / revenue * 100",
            "required_columns": ["profit", "revenue"],
            "description": "利润率 = 利润 / 收入 × 100%",
        },
        "growth_rate": {
            "name": "增长率",
            "formula": "(current - previous) / previous * 100",
            "required_columns": ["current", "previous"],
            "description": "增长率 = (本期 - 上期) / 上期 × 100%",
        },
        "conversion_rate": {
            "name": "转化率",
            "formula": "conversions / visitors * 100",
            "required_columns": ["conversions", "visitors"],
            "description": "转化率 = 转化数 / 访问数 × 100%",
        },
        "avg_order_value": {
            "name": "客单价",
            "formula": "revenue / orders",
            "required_columns": ["revenue", "orders"],
            "description": "客单价 = 收入 / 订单数",
        },
        "retention_rate": {
            "name": "留存率",
            "formula": "retained / total * 100",
            "required_columns": ["retained", "total"],
            "description": "留存率 = 留存用户 / 总用户 × 100%",
        },
    }

    @staticmethod
    def list_metric_templates() -> dict:
        """List all available metric templates."""
        return {
            "templates": [
                {
                    "id": tid,
                    "name": t["name"],
                    "formula": t["formula"],
                    "required_columns": t["required_columns"],
                    "description": t["description"],
                }
                for tid, t in MetricDefinitionService.METRIC_TEMPLATES.items()
            ]
        }

    @staticmethod
    def apply_metric_template(
        df: pd.DataFrame,
        template_id: str,
        column_mapping: Dict[str, str],
        new_column: Optional[str] = None,
    ) -> dict:
        """
        Apply a predefined metric template.

        Args:
            df: Input DataFrame.
            template_id: ID of the metric template.
            column_mapping: Mapping from template variables to DataFrame columns.
            new_column: Name for the new column (default: template name).

        Returns:
            dict with metric column added.
        """
        if template_id not in MetricDefinitionService.METRIC_TEMPLATES:
            return {"error": f"Unknown template: {template_id}"}

        template = MetricDefinitionService.METRIC_TEMPLATES[template_id]
        formula = template["formula"]

        # Replace variable names in formula
        for var, col in column_mapping.items():
            formula = formula.replace(var, col)

        new_col = new_column or template["name"]

        return MetricDefinitionService.create_derived_column(df, new_col, formula)


class DatasetOperationService:
    """
    数据集操作服务类

    提供数据集级别的操作功能，包括集合操作（并集、交集、差集）、
    数据合并（join/merge）、数据追加（添加行/列）和数据转置等功能。
    """

    # ==================== 1. 集合操作 (Set Operations) ====================

    @staticmethod
    def set_union(
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        on: Optional[List[str]] = None,
        keep: str = "first",
    ) -> dict:
        """
        数据集并集操作 - 合并两个数据集并去重。

        Args:
            df1: 第一个数据集。
            df2: 第二个数据集。
            on: 用于去重的列（None = 所有列）。
            keep: 重复值保留策略: 'first', 'last', False。

        Returns:
            dict 包含并集结果。
        """
        try:
            # 合并数据集
            combined = pd.concat([df1, df2], ignore_index=True)

            # 去重
            if on is None:
                result_df = combined.drop_duplicates(keep=keep)
            else:
                result_df = combined.drop_duplicates(subset=on, keep=keep)

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "rows_df1": len(df1),
                "rows_df2": len(df2),
                "rows_result": len(result_df),
                "duplicates_removed": len(combined) - len(result_df),
                "operation": "union",
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def set_intersection(
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        on: Optional[List[str]] = None,
    ) -> dict:
        """
        数据集交集操作 - 返回两个数据集共有的记录。

        Args:
            df1: 第一个数据集。
            df2: 第二个数据集。
            on: 用于比较的列（None = 所有列）。

        Returns:
            dict 包含交集结果。
        """
        try:
            if on is None:
                # 使用所有列
                on = df1.columns.tolist()

            # 创建合并键
            df1['_merge_key'] = df1[on].astype(str).agg('_'.join, axis=1)
            df2['_merge_key'] = df2[on].astype(str).agg('_'.join, axis=1)

            # 找出交集
            common_keys = set(df1['_merge_key']).intersection(set(df2['_merge_key']))
            result_df = df1[df1['_merge_key'].isin(common_keys)].drop(columns=['_merge_key'])

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "rows_df1": len(df1),
                "rows_df2": len(df2),
                "rows_result": len(result_df),
                "operation": "intersection",
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def set_difference(
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        on: Optional[List[str]] = None,
        direction: str = "left",
    ) -> dict:
        """
        数据集差集操作 - 返回在 df1 中但不在 df2 中的记录。

        Args:
            df1: 第一个数据集（被减数）。
            df2: 第二个数据集（减数）。
            on: 用于比较的列（None = 所有列）。
            direction: 'left' (df1 - df2), 'right' (df2 - df1), 'both' (对称差集)。

        Returns:
            dict 包含差集结果。
        """
        try:
            if on is None:
                on = df1.columns.tolist()

            # 创建合并键
            df1_copy = df1.copy()
            df2_copy = df2.copy()
            df1_copy['_merge_key'] = df1_copy[on].astype(str).agg('_'.join, axis=1)
            df2_copy['_merge_key'] = df2_copy[on].astype(str).agg('_'.join, axis=1)

            keys1 = set(df1_copy['_merge_key'])
            keys2 = set(df2_copy['_merge_key'])

            if direction == "left":
                diff_keys = keys1 - keys2
                result_df = df1_copy[df1_copy['_merge_key'].isin(diff_keys)].drop(columns=['_merge_key'])
            elif direction == "right":
                diff_keys = keys2 - keys1
                result_df = df2_copy[df2_copy['_merge_key'].isin(diff_keys)].drop(columns=['_merge_key'])
            elif direction == "both":
                diff_keys = keys1.symmetric_difference(keys2)
                result1 = df1_copy[df1_copy['_merge_key'].isin(diff_keys)]
                result2 = df2_copy[df2_copy['_merge_key'].isin(diff_keys)]
                result_df = pd.concat([result1, result2], ignore_index=True).drop(columns=['_merge_key'])
            else:
                return {"error": f"Unknown direction: {direction}. Use 'left', 'right', or 'both'."}

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "rows_df1": len(df1),
                "rows_df2": len(df2),
                "rows_result": len(result_df),
                "direction": direction,
                "operation": "difference",
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 2. 数据合并 (Merge Operations) ====================

    @staticmethod
    def merge_datasets(
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        on: Optional[Union[str, List[str]]] = None,
        left_on: Optional[Union[str, List[str]]] = None,
        right_on: Optional[Union[str, List[str]]] = None,
        how: str = "inner",
        suffixes: tuple = ("_x", "_y"),
    ) -> dict:
        """
        合并两个数据集（SQL-style join）。

        Args:
            df1: 左数据集。
            df2: 右数据集。
            on: 合并键列（两个数据集共有）。
            left_on: 左数据集合并键。
            right_on: 右数据集合并键。
            how: 合并方式: 'inner', 'left', 'right', 'outer', 'cross'。
            suffixes: 重复列名后缀。

        Returns:
            dict 包含合并结果。
        """
        try:
            merge_kwargs = {
                "how": how,
                "suffixes": suffixes,
            }

            if on:
                merge_kwargs["on"] = on
            elif left_on and right_on:
                merge_kwargs["left_on"] = left_on
                merge_kwargs["right_on"] = right_on
            else:
                return {"error": "Must specify 'on' or both 'left_on' and 'right_on'"}

            result_df = pd.merge(df1, df2, **merge_kwargs)

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "rows_left": len(df1),
                "rows_right": len(df2),
                "rows_result": len(result_df),
                "merge_type": how,
                "operation": "merge",
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def join_datasets(
        df1: pd.DataFrame,
        df2: pd.DataFrame,
        on: Optional[str] = None,
        how: str = "left",
        lsuffix: str = "_left",
        rsuffix: str = "_right",
    ) -> dict:
        """
        基于索引的数据集连接。

        Args:
            df1: 左数据集。
            df2: 右数据集。
            on: 用于对齐的列（设为索引）。
            how: 连接方式: 'left', 'right', 'outer', 'inner'。
            lsuffix: 左表重复列后缀。
            rsuffix: 右表重复列后缀。

        Returns:
            dict 包含连接结果。
        """
        try:
            if on:
                result_df = df1.set_index(on).join(
                    df2.set_index(on),
                    how=how,
                    lsuffix=lsuffix,
                    rsuffix=rsuffix,
                ).reset_index()
            else:
                result_df = df1.join(df2, how=how, lsuffix=lsuffix, rsuffix=rsuffix)

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "rows_left": len(df1),
                "rows_right": len(df2),
                "rows_result": len(result_df),
                "join_type": how,
                "operation": "join",
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 3. 数据追加 (Append Operations) ====================

    @staticmethod
    def append_rows(
        df: pd.DataFrame,
        rows: List[Dict[str, Any]],
        ignore_index: bool = True,
    ) -> dict:
        """
        向数据集追加行。

        Args:
            df: 原始数据集。
            rows: 要追加的行列表（每行是一个字典）。
            ignore_index: 是否忽略索引重新编号。

        Returns:
            dict 包含追加后的结果。
        """
        try:
            rows_df = pd.DataFrame(rows)
            result_df = pd.concat([df, rows_df], ignore_index=ignore_index)

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "rows_before": len(df),
                "rows_added": len(rows),
                "rows_after": len(result_df),
                "operation": "append_rows",
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def append_columns(
        df: pd.DataFrame,
        columns: Dict[str, List[Any]],
    ) -> dict:
        """
        向数据集追加列。

        Args:
            df: 原始数据集。
            columns: 要追加的列字典 {列名: 值列表}。

        Returns:
            dict 包含追加后的结果。
        """
        try:
            result_df = df.copy()
            new_columns = []

            for col_name, values in columns.items():
                if len(values) != len(df):
                    return {"error": f"Column '{col_name}' length ({len(values)}) doesn't match DataFrame length ({len(df)})"}
                result_df[col_name] = values
                new_columns.append(col_name)

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "cols_before": len(df.columns),
                "cols_added": len(new_columns),
                "cols_after": len(result_df.columns),
                "new_columns": new_columns,
                "operation": "append_columns",
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def insert_column(
        df: pd.DataFrame,
        column: str,
        values: List[Any],
        position: Optional[int] = None,
        after: Optional[str] = None,
    ) -> dict:
        """
        在指定位置插入列。

        Args:
            df: 原始数据集。
            column: 新列名。
            values: 列值列表。
            position: 插入位置（0-based，None = 末尾）。
            after: 在某列之后插入（优先级高于 position）。

        Returns:
            dict 包含插入后的结果。
        """
        try:
            if len(values) != len(df):
                return {"error": f"Values length ({len(values)}) doesn't match DataFrame length ({len(df)})"}

            result_df = df.copy()

            if after and after in result_df.columns:
                position = result_df.columns.get_loc(after) + 1

            if position is None or position >= len(result_df.columns):
                result_df[column] = values
            else:
                # 在指定位置插入
                cols = result_df.columns.tolist()
                cols.insert(position, column)
                result_df[column] = values
                result_df = result_df[cols]

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "inserted_at": position if position is not None else len(result_df.columns) - 1,
                "operation": "insert_column",
            }
        except Exception as e:
            return {"error": str(e)}

    # ==================== 4. 数据转置 (Transpose) ====================

    @staticmethod
    def transpose_dataset(
        df: pd.DataFrame,
        id_columns: Optional[List[str]] = None,
        var_name: str = "variable",
        value_name: str = "value",
        reset_index: bool = True,
    ) -> dict:
        """
        转置数据集（行变列，列变行）。

        Args:
            df: 原始数据集。
            id_columns: 保持不变的标识列（将被设置为索引）。
            var_name: 转置后原列名所在的新列名。
            value_name: 转置后值所在的新列名。
            reset_index: 是否重置索引。

        Returns:
            dict 包含转置后的结果。
        """
        try:
            if id_columns:
                # 使用 melt 进行部分转置
                value_vars = [c for c in df.columns if c not in id_columns]
                result_df = df.melt(
                    id_vars=id_columns,
                    value_vars=value_vars,
                    var_name=var_name,
                    value_name=value_name,
                )
            else:
                # 完全转置
                result_df = df.T
                if reset_index:
                    result_df = result_df.reset_index()
                    if len(result_df.columns) == len(df) + 1:
                        result_df.columns = [var_name] + [f"row_{i}" for i in range(len(df))]

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "original_shape": list(df.shape),
                "operation": "transpose",
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def pivot_transpose(
        df: pd.DataFrame,
        index: str,
        columns: str,
        values: str,
        aggfunc: str = "first",
    ) -> dict:
        """
        透视转置 - 将长格式转为宽格式。

        Args:
            df: 原始数据集（长格式）。
            index: 作为新行索引的列。
            columns: 作为新列名的列。
            values: 作为值的列。
            aggfunc: 聚合函数（当有多值时）。

        Returns:
            dict 包含透视转置后的结果。
        """
        try:
            result_df = df.pivot_table(
                index=index,
                columns=columns,
                values=values,
                aggfunc=aggfunc,
            ).reset_index()

            # 展平列名
            result_df.columns.name = None
            if isinstance(result_df.columns, pd.MultiIndex):
                result_df.columns = ['_'.join(filter(None, col)) if isinstance(col, tuple) else col
                                     for col in result_df.columns.values]

            return {
                "data": result_df.to_dict(orient="records"),
                "columns": result_df.columns.tolist(),
                "shape": list(result_df.shape),
                "original_shape": list(df.shape),
                "operation": "pivot_transpose",
            }
        except Exception as e:
            return {"error": str(e)}
