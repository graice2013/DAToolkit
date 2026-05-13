"""
数据预处理服务模块（Data Preprocessing Service）

本模块提供了全面的数据预处理能力，是数据分析流水线中的核心环节。
所有方法均为无状态的静态函数，不依赖数据库，直接对 pandas DataFrame 进行操作。

主要功能：
    - 数据质量诊断（data_quality_report）：完整性、唯一性、类型分布等
    - 缺失值处理（handle_missing_values）：删除、均值/中位数/众数填充、前向/后向填充、插值
    - 异常值检测与处理（detect_outliers / handle_outliers）：IQR 法、Z-score 法
    - 重复值处理（handle_duplicates）：删除或标记重复行
    - 编码（encode_columns）：One-Hot 编码、标签编码、有序编码
    - 缩放（scale_columns）：标准化、归一化、鲁棒缩放、最大绝对值缩放
    - 特征工程（filter_by_variance / filter_by_correlation / bin_column / extract_datetime_features）：
      方差过滤、相关性过滤、分箱、日期特征提取

依赖：
    - pandas 用于数据处理
    - numpy 用于数值计算
    - scipy 用于统计计算（Z-score）
    - sklearn.preprocessing 用于标签编码
"""

from typing import Optional, List, Dict, Any, Union
import pandas as pd
import numpy as np
from scipy import stats


class PreprocessingService:
    """
    数据预处理服务类

    提供全面的数据预处理静态方法集合。所有方法均为无状态静态函数，
    接收 pandas DataFrame 作为输入，返回处理结果字典。
    """

    # ==================== 1. 数据质量诊断 ====================

    @staticmethod
    def data_quality_report(df: pd.DataFrame) -> dict:
        """
        Generate a comprehensive data quality report.

        Returns dict with keys:
            total_rows, total_columns, memory_usage_kb,
            columns: list of per-column stats (name, dtype, non_null, null_count,
                     null_pct, unique_count, is_numeric, is_constant,
                     min/max/mean/std for numeric, top_value/top_freq for all)
        """
        if df.empty:
            return {"error": "Empty DataFrame", "total_rows": 0, "total_columns": 0}

        col_reports = []
        for col in df.columns:
            series = df[col]
            is_numeric = pd.api.types.is_numeric_dtype(series)
            is_constant = series.nunique(dropna=False) <= 1
            null_count = int(series.isnull().sum())
            null_pct = round(null_count / len(df) * 100, 2) if len(df) > 0 else 0
            unique_count = int(series.nunique(dropna=False))

            entry: Dict[str, Any] = {
                "name": col,
                "dtype": str(series.dtype),
                "non_null_count": int(series.count()),
                "null_count": null_count,
                "null_pct": null_pct,
                "unique_count": unique_count,
                "is_numeric": is_numeric,
                "is_constant": is_constant,
            }

            if is_numeric and not is_constant:
                entry.update({
                    "min": float(series.min()) if pd.notna(series.min()) else None,
                    "max": float(series.max()) if pd.notna(series.max()) else None,
                    "mean": float(series.mean()) if pd.notna(series.mean()) else None,
                    "std": float(series.std()) if pd.notna(series.std()) else None,
                    "median": float(series.median()) if pd.notna(series.median()) else None,
                    "skewness": round(float(series.skew()), 4) if pd.notna(series.skew()) else None,
                    "kurtosis": round(float(series.kurtosis()), 4) if pd.notna(series.kurtosis()) else None,
                })

            # Top value / frequency
            if len(series) > 0:
                vc = series.value_counts(dropna=False)
                entry["top_value"] = str(vc.index[0])
                entry["top_freq"] = int(vc.iloc[0])
                entry["top_freq_pct"] = round(vc.iloc[0] / len(series) * 100, 2)

            col_reports.append(entry)

        return {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "memory_usage_kb": round(df.memory_usage(deep=True).sum() / 1024, 2),
            "duplicate_rows": int(df.duplicated().sum()),
            "duplicate_pct": round(df.duplicated().sum() / len(df) * 100, 2) if len(df) > 0 else 0,
            "columns": col_reports,
        }

    # ==================== 2. 缺失值处理 ====================

    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame,
        strategy: str = "drop",
        columns: Optional[List[str]] = None,
        fill_value: Optional[Union[float, str]] = None,
    ) -> dict:
        """
        Handle missing values in the DataFrame.

        Args:
            df: Input DataFrame.
            strategy: One of 'drop', 'fill_mean', 'fill_median', 'fill_mode',
                      'fill_constant', 'fill_ffill', 'fill_bfill', 'fill_interpolate'.
            columns: Columns to process (None = all).
            fill_value: Required when strategy='fill_constant'.

        Returns:
            dict with 'data' (list of row dicts), 'columns', 'changes' summary.
        """
        result_df = df.copy()
        cols = columns if columns else df.columns.tolist()
        cols = [c for c in cols if c in df.columns]

        if strategy == "drop":
            before = len(result_df)
            result_df = result_df.dropna(subset=cols)
            changes = {"action": "drop_rows", "rows_removed": before - len(result_df)}

        elif strategy == "fill_mean":
            filled = {}
            for c in cols:
                if pd.api.types.is_numeric_dtype(result_df[c]):
                    n_filled = int(result_df[c].isnull().sum())
                    result_df[c] = result_df[c].fillna(result_df[c].mean())
                    filled[c] = n_filled
            changes = {"action": "fill_mean", "filled": filled}

        elif strategy == "fill_median":
            filled = {}
            for c in cols:
                if pd.api.types.is_numeric_dtype(result_df[c]):
                    n_filled = int(result_df[c].isnull().sum())
                    result_df[c] = result_df[c].fillna(result_df[c].median())
                    filled[c] = n_filled
            changes = {"action": "fill_median", "filled": filled}

        elif strategy == "fill_mode":
            filled = {}
            for c in cols:
                n_filled = int(result_df[c].isnull().sum())
                mode = result_df[c].mode()
                if not mode.empty:
                    result_df[c] = result_df[c].fillna(mode.iloc[0])
                filled[c] = n_filled
            changes = {"action": "fill_mode", "filled": filled}

        elif strategy == "fill_constant":
            if fill_value is None:
                return {"error": "fill_value is required for strategy 'fill_constant'"}
            filled = {}
            for c in cols:
                n_filled = int(result_df[c].isnull().sum())
                result_df[c] = result_df[c].fillna(fill_value)
                filled[c] = n_filled
            changes = {"action": "fill_constant", "fill_value": fill_value, "filled": filled}

        elif strategy == "fill_ffill":
            filled = {}
            for c in cols:
                n_filled = int(result_df[c].isnull().sum())
                result_df[c] = result_df[c].ffill().bfill()
                filled[c] = n_filled
            changes = {"action": "fill_ffill", "filled": filled}

        elif strategy == "fill_bfill":
            filled = {}
            for c in cols:
                n_filled = int(result_df[c].isnull().sum())
                result_df[c] = result_df[c].bfill().ffill()
                filled[c] = n_filled
            changes = {"action": "fill_bfill", "filled": filled}

        elif strategy == "fill_interpolate":
            filled = {}
            for c in cols:
                if pd.api.types.is_numeric_dtype(result_df[c]):
                    n_filled = int(result_df[c].isnull().sum())
                    result_df[c] = result_df[c].interpolate(method="linear").bfill().ffill()
                    filled[c] = n_filled
            changes = {"action": "fill_interpolate", "filled": filled}

        else:
            return {"error": f"Unknown strategy: {strategy}"}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "changes": changes,
        }

    # ==================== 3. 异常值检测与处理 ====================

    @staticmethod
    def detect_outliers(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "iqr",
        factor: float = 1.5,
    ) -> dict:
        """
        Detect outliers in numeric columns.

        Args:
            df: Input DataFrame.
            columns: Columns to check (None = all numeric).
            method: 'iqr' (Interquartile Range) or 'zscore'.
            factor: IQR multiplier (default 1.5) or Z-score threshold (default 3.0).

        Returns:
            dict with per-column outlier indices and bounds.
        """
        if df.empty:
            return {"error": "Empty DataFrame"}

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        else:
            columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

        if not columns:
            return {"error": "No numeric columns available"}

        results = {}
        for col in columns:
            series = df[col].dropna()
            if len(series) < 4:
                results[col] = {"outlier_indices": [], "count": 0, "method": method}
                continue

            if method == "iqr":
                q1 = series.quantile(0.25)
                q3 = series.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - factor * iqr
                upper = q3 + factor * iqr
                mask = (series < lower) | (series > upper)
                outlier_idx = series[mask].index.tolist()
                results[col] = {
                    "method": "iqr",
                    "factor": factor,
                    "q1": float(q1),
                    "q3": float(q3),
                    "iqr": float(iqr),
                    "lower_bound": float(lower),
                    "upper_bound": float(upper),
                    "outlier_indices": outlier_idx,
                    "outlier_values": [float(v) for v in series[mask].tolist()],
                    "count": len(outlier_idx),
                }

            elif method == "zscore":
                z = np.abs(stats.zscore(series))
                mask = z > factor
                outlier_idx = series[mask].index.tolist()
                results[col] = {
                    "method": "zscore",
                    "threshold": factor,
                    "outlier_indices": outlier_idx,
                    "outlier_values": [float(v) for v in series[mask].tolist()],
                    "count": len(outlier_idx),
                }

            else:
                return {"error": f"Unknown method: {method}. Use 'iqr' or 'zscore'."}

        total_outliers = sum(r.get("count", 0) for r in results.values())
        results["_summary"] = {"total_outliers": total_outliers, "columns_checked": len(columns)}
        return results

    @staticmethod
    def handle_outliers(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "iqr",
        factor: float = 1.5,
        action: str = "clip",
    ) -> dict:
        """
        Handle outliers by clipping, removing, or replacing.

        Args:
            df: Input DataFrame.
            columns: Columns to process (None = all numeric).
            method: 'iqr' or 'zscore'.
            factor: Threshold factor.
            action: 'clip' (winsorize to bounds), 'remove' (drop rows), 'replace_nan' (set to NaN).

        Returns:
            dict with processed data and change summary.
        """
        result_df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        else:
            columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

        if not columns:
            return {"error": "No numeric columns available"}

        changes = {}
        for col in columns:
            series = result_df[col].dropna()
            if len(series) < 4:
                changes[col] = {"count": 0}
                continue

            if method == "iqr":
                q1 = series.quantile(0.25)
                q3 = series.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - factor * iqr
                upper = q3 + factor * iqr
            else:  # zscore
                mean = series.mean()
                std = series.std()
                if std == 0:
                    changes[col] = {"count": 0}
                    continue
                lower = mean - factor * std
                upper = mean + factor * std

            mask = (result_df[col] < lower) | (result_df[col] > upper)
            n_outliers = int(mask.sum())

            if action == "clip":
                result_df[col] = result_df[col].clip(lower=lower, upper=upper)
            elif action == "remove":
                result_df = result_df[~mask]
            elif action == "replace_nan":
                result_df.loc[mask, col] = np.nan
            else:
                return {"error": f"Unknown action: {action}. Use 'clip', 'remove', or 'replace_nan'."}

            changes[col] = {"count": n_outliers, "action": action}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "changes": changes,
        }

    # ==================== 4. 重复值处理 ====================

    @staticmethod
    def handle_duplicates(
        df: pd.DataFrame,
        subset: Optional[List[str]] = None,
        action: str = "remove",
        keep: str = "first",
    ) -> dict:
        """
        Detect or remove duplicate rows.

        Args:
            df: Input DataFrame.
            subset: Columns to consider (None = all columns).
            action: 'remove' or 'mark' (adds '_is_duplicate' column).
            keep: Which duplicate to keep ('first', 'last', False).

        Returns:
            dict with processed data and summary.
        """
        result_df = df.copy()
        dup_mask = result_df.duplicated(subset=subset, keep=keep)
        n_dups = int(dup_mask.sum())

        if action == "remove":
            result_df = result_df[~dup_mask]
            changes = {"action": "remove", "rows_removed": n_dups}
        elif action == "mark":
            result_df["_is_duplicate"] = dup_mask
            changes = {"action": "mark", "duplicates_found": n_dups}
        else:
            return {"error": f"Unknown action: {action}. Use 'remove' or 'mark'."}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "changes": changes,
        }

    # ==================== 5. 编码 ====================

    @staticmethod
    def encode_columns(
        df: pd.DataFrame,
        columns: List[str],
        method: str = "onehot",
        drop_first: bool = False,
    ) -> dict:
        """
        Encode categorical columns.

        Args:
            df: Input DataFrame.
            columns: Columns to encode.
            method: 'onehot', 'label', or 'ordinal'.
            drop_first: For onehot, drop first category to avoid multicollinearity.

        Returns:
            dict with encoded data and mapping info.
        """
        result_df = df.copy()
        cols = [c for c in columns if c in df.columns]
        if not cols:
            return {"error": "No valid columns specified"}

        mappings = {}

        if method == "onehot":
            for col in cols:
                dummies = pd.get_dummies(result_df[col], prefix=col, drop_first=drop_first, dtype=int)
                mappings[col] = {
                    "method": "onehot",
                    "categories": result_df[col].dropna().unique().tolist(),
                    "new_columns": dummies.columns.tolist(),
                }
                result_df = pd.concat([result_df.drop(columns=[col]), dummies], axis=1)

        elif method == "label":
            from sklearn.preprocessing import LabelEncoder
            for col in cols:
                le = LabelEncoder()
                valid_mask = result_df[col].notna()
                encoded = pd.Series(np.nan, index=result_df.index)
                if valid_mask.any():
                    encoded[valid_mask] = le.fit_transform(result_df.loc[valid_mask, col])
                mappings[col] = {
                    "method": "label",
                    "classes": [str(c) for c in le.classes_.tolist()],
                }
                result_df[col] = encoded

        elif method == "ordinal":
            for col in cols:
                cats = result_df[col].dropna().unique().tolist()
                cat_map = {v: i for i, v in enumerate(cats)}
                result_df[col] = result_df[col].map(cat_map)
                mappings[col] = {
                    "method": "ordinal",
                    "mapping": {str(k): v for k, v in cat_map.items()},
                }

        else:
            return {"error": f"Unknown method: {method}. Use 'onehot', 'label', or 'ordinal'."}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "mappings": mappings,
        }

    # ==================== 6. 缩放 ====================

    @staticmethod
    def scale_columns(
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "standard",
    ) -> dict:
        """
        Scale numeric columns.

        Args:
            df: Input DataFrame.
            columns: Columns to scale (None = all numeric).
            method: 'standard' (z-score), 'minmax' (0-1), 'robust' (median/IQR), 'maxabs' (-1 to 1).

        Returns:
            dict with scaled data and scaler parameters.
        """
        result_df = df.copy()

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        else:
            columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

        if not columns:
            return {"error": "No numeric columns available"}

        params = {}

        for col in columns:
            series = result_df[col].dropna()
            if len(series) == 0:
                continue

            if method == "standard":
                mean = float(series.mean())
                std = float(series.std())
                if std == 0:
                    params[col] = {"method": "standard", "mean": mean, "std": std, "skipped": True}
                    continue
                result_df[col] = (result_df[col] - mean) / std
                params[col] = {"method": "standard", "mean": mean, "std": std}

            elif method == "minmax":
                min_v = float(series.min())
                max_v = float(series.max())
                if max_v == min_v:
                    params[col] = {"method": "minmax", "min": min_v, "max": max_v, "skipped": True}
                    continue
                result_df[col] = (result_df[col] - min_v) / (max_v - min_v)
                params[col] = {"method": "minmax", "min": min_v, "max": max_v}

            elif method == "robust":
                median = float(series.median())
                q1 = float(series.quantile(0.25))
                q3 = float(series.quantile(0.75))
                iqr = q3 - q1
                if iqr == 0:
                    params[col] = {"method": "robust", "median": median, "iqr": iqr, "skipped": True}
                    continue
                result_df[col] = (result_df[col] - median) / iqr
                params[col] = {"method": "robust", "median": median, "iqr": iqr}

            elif method == "maxabs":
                max_abs = float(series.abs().max())
                if max_abs == 0:
                    params[col] = {"method": "maxabs", "max_abs": max_abs, "skipped": True}
                    continue
                result_df[col] = result_df[col] / max_abs
                params[col] = {"method": "maxabs", "max_abs": max_abs}

            else:
                return {"error": f"Unknown method: {method}. Use 'standard', 'minmax', 'robust', or 'maxabs'."}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "shape": list(result_df.shape),
            "params": params,
        }

    # ==================== 7. 特征工程 ====================

    @staticmethod
    def filter_by_variance(
        df: pd.DataFrame,
        threshold: float = 0.0,
    ) -> dict:
        """
        Remove low-variance numeric columns.

        Args:
            df: Input DataFrame.
            threshold: Minimum variance to keep a column.

        Returns:
            dict with filtered column list and variances.
        """
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        variances = {}
        kept = []
        removed = []

        for col in numeric_cols:
            v = float(df[col].var(skipna=True)) if df[col].count() > 1 else 0.0
            variances[col] = round(v, 6)
            if v > threshold:
                kept.append(col)
            else:
                removed.append(col)

        return {
            "kept_columns": kept,
            "removed_columns": removed,
            "variances": variances,
            "threshold": threshold,
        }

    @staticmethod
    def filter_by_correlation(
        df: pd.DataFrame,
        threshold: float = 0.9,
    ) -> dict:
        """
        Identify highly correlated numeric column pairs.

        Args:
            df: Input DataFrame.
            threshold: Correlation threshold (absolute value).

        Returns:
            dict with correlated pairs and suggested columns to remove.
        """
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) < 2:
            return {"error": "Need at least 2 numeric columns"}

        corr = df[numeric_cols].corr().abs()
        pairs = []
        to_remove = set()

        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                val = corr.iloc[i, j]
                if val > threshold:
                    pairs.append({
                        "col_a": numeric_cols[i],
                        "col_b": numeric_cols[j],
                        "correlation": round(float(val), 4),
                    })
                    to_remove.add(numeric_cols[j])  # keep the first one

        return {
            "highly_correlated_pairs": pairs,
            "suggested_removal": sorted(to_remove),
            "threshold": threshold,
        }

    @staticmethod
    def bin_column(
        df: pd.DataFrame,
        column: str,
        n_bins: int = 5,
        strategy: str = "quantile",
        labels: Optional[List[str]] = None,
    ) -> dict:
        """
        Bin a numeric column into discrete categories.

        Args:
            df: Input DataFrame.
            column: Column to bin.
            n_bins: Number of bins.
            strategy: 'quantile', 'equal_width', or 'custom_edges'.
            labels: Optional bin labels.

        Returns:
            dict with binned data and bin edges.
        """
        if column not in df.columns:
            return {"error": f"Column '{column}' not found"}
        if not pd.api.types.is_numeric_dtype(df[column]):
            return {"error": f"Column '{column}' is not numeric"}

        result_df = df.copy()
        col_data = result_df[column].dropna()

        if strategy == "quantile":
            result_df[f"{column}_binned"] = pd.qcut(
                col_data, q=n_bins, labels=labels, duplicates="drop"
            )
            edges = list(pd.qcut(col_data, q=n_bins, retbins=True, duplicates="drop")[1])
        elif strategy == "equal_width":
            result_df[f"{column}_binned"] = pd.cut(
                col_data, bins=n_bins, labels=labels
            )
            edges = list(pd.cut(col_data, bins=n_bins, retbins=True)[1])
        else:
            return {"error": f"Unknown strategy: {strategy}. Use 'quantile' or 'equal_width'."}

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "new_column": f"{column}_binned",
            "bin_edges": [float(e) for e in edges],
            "strategy": strategy,
            "n_bins": n_bins,
        }

    @staticmethod
    def extract_datetime_features(
        df: pd.DataFrame,
        column: str,
        features: Optional[List[str]] = None,
    ) -> dict:
        """
        Extract features from a datetime column.

        Args:
            df: Input DataFrame.
            column: Datetime column name.
            features: Features to extract (year, month, day, hour, minute,
                      dayofweek, quarter, weekofyear, is_weekend).
                      None = all.

        Returns:
            dict with new columns added.
        """
        if column not in df.columns:
            return {"error": f"Column '{column}' not found"}

        result_df = df.copy()
        dt_series = pd.to_datetime(result_df[column], errors="coerce")

        all_features = [
            "year", "month", "day", "hour", "minute",
            "dayofweek", "quarter", "weekofyear", "is_weekend",
        ]
        if features is None:
            features = all_features

        new_cols = []
        for feat in features:
            if feat == "year":
                result_df[f"{column}_year"] = dt_series.dt.year
            elif feat == "month":
                result_df[f"{column}_month"] = dt_series.dt.month
            elif feat == "day":
                result_df[f"{column}_day"] = dt_series.dt.day
            elif feat == "hour":
                result_df[f"{column}_hour"] = dt_series.dt.hour
            elif feat == "minute":
                result_df[f"{column}_minute"] = dt_series.dt.minute
            elif feat == "dayofweek":
                result_df[f"{column}_dayofweek"] = dt_series.dt.dayofweek
            elif feat == "quarter":
                result_df[f"{column}_quarter"] = dt_series.dt.quarter
            elif feat == "weekofyear":
                result_df[f"{column}_weekofyear"] = dt_series.dt.isocalendar().week.astype(int)
            elif feat == "is_weekend":
                result_df[f"{column}_is_weekend"] = (dt_series.dt.dayofweek >= 5).astype(int)
            else:
                continue
            new_cols.append(f"{column}_{feat}")

        return {
            "data": result_df.to_dict(orient="records"),
            "columns": result_df.columns.tolist(),
            "new_columns": new_cols,
            "features_extracted": features,
        }
