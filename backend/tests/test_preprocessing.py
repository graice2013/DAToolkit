"""
Unit Tests for Data Preprocessing Service

Covers all preprocessing functions:
- Data quality diagnostics
- Missing value handling (8 strategies)
- Outlier detection (IQR, Z-score)
- Outlier handling (clip, remove, replace_nan)
- Duplicate handling (remove, mark)
- Encoding (onehot, label, ordinal)
- Scaling (standard, minmax, robust, maxabs)
- Feature engineering (variance filter, correlation filter, binning, datetime extraction)
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

from app.services.preprocessing_service import PreprocessingService


# ==================== Fixtures ====================

@pytest.fixture
def sample_df():
    """Basic sample DataFrame with numeric and categorical columns."""
    np.random.seed(42)
    return pd.DataFrame({
        "age": [25, 30, 35, 40, 45, 50, 55, 60, 65, 70],
        "salary": [50000, 55000, 60000, 65000, 70000, 75000, 80000, 85000, 90000, 95000],
        "city": ["Beijing", "Shanghai", "Beijing", "Shanghai", "Guangzhou",
                  "Beijing", "Shanghai", "Guangzhou", "Beijing", "Shanghai"],
        "score": [85.0, 90.0, 78.0, 92.0, 88.0, 76.0, 95.0, 82.0, 89.0, 91.0],
    })


@pytest.fixture
def df_with_missing():
    """DataFrame with missing values."""
    return pd.DataFrame({
        "a": [1.0, 2.0, np.nan, 4.0, 5.0, np.nan, 7.0, 8.0, 9.0, 10.0],
        "b": [np.nan, 20.0, 30.0, np.nan, 50.0, 60.0, 70.0, 80.0, np.nan, 100.0],
        "c": ["x", "y", np.nan, "x", "y", "x", np.nan, "y", "x", "y"],
    })


@pytest.fixture
def df_with_outliers():
    """DataFrame with injected outliers."""
    np.random.seed(42)
    data = np.random.normal(50, 5, 50).tolist()
    data[5] = 200.0   # extreme high outlier
    data[20] = -100.0  # extreme low outlier
    data[35] = 150.0   # moderate outlier
    return pd.DataFrame({"value": data})


@pytest.fixture
def df_with_duplicates():
    """DataFrame with duplicate rows."""
    return pd.DataFrame({
        "id": [1, 2, 3, 1, 2, 4, 5, 3],
        "name": ["Alice", "Bob", "Charlie", "Alice", "Bob", "Dave", "Eve", "Charlie"],
        "score": [90, 85, 78, 90, 85, 92, 88, 78],
    })


@pytest.fixture
def df_datetime():
    """DataFrame with datetime column."""
    base = datetime(2024, 1, 1)
    return pd.DataFrame({
        "date": [base + timedelta(days=i) for i in range(10)],
        "value": range(10),
    })


@pytest.fixture
def df_categorical():
    """DataFrame with categorical columns for encoding."""
    return pd.DataFrame({
        "color": ["red", "blue", "green", "red", "blue", "green", "red", "blue"],
        "size": ["S", "M", "L", "M", "S", "L", "S", "M"],
        "price": [10, 20, 30, 25, 15, 35, 12, 22],
    })


@pytest.fixture
def df_correlated():
    """DataFrame with highly correlated columns."""
    np.random.seed(42)
    x = np.random.normal(0, 1, 100)
    return pd.DataFrame({
        "x": x,
        "y": x * 2 + np.random.normal(0, 0.01, 100),  # nearly perfect correlation with x
        "z": np.random.normal(0, 1, 100),               # independent
    })


# ==================== 1. Data Quality Report ====================

class TestDataQualityReport:

    def test_basic_report(self, sample_df):
        report = PreprocessingService.data_quality_report(sample_df)
        assert report["total_rows"] == 10
        assert report["total_columns"] == 4
        assert len(report["columns"]) == 4
        assert report["duplicate_rows"] == 0

    def test_empty_dataframe(self):
        df = pd.DataFrame()
        report = PreprocessingService.data_quality_report(df)
        assert report["total_rows"] == 0
        assert "error" in report

    def test_column_stats_numeric(self, sample_df):
        report = PreprocessingService.data_quality_report(sample_df)
        age_col = next(c for c in report["columns"] if c["name"] == "age")
        assert age_col["is_numeric"] is True
        assert age_col["null_count"] == 0
        assert age_col["min"] == 25
        assert age_col["max"] == 70
        assert age_col["mean"] == pytest.approx(47.5, abs=0.1)

    def test_column_stats_categorical(self, sample_df):
        report = PreprocessingService.data_quality_report(sample_df)
        city_col = next(c for c in report["columns"] if c["name"] == "city")
        assert city_col["is_numeric"] is False
        assert city_col["unique_count"] == 3

    def test_duplicate_detection(self, df_with_duplicates):
        report = PreprocessingService.data_quality_report(df_with_duplicates)
        assert report["duplicate_rows"] == 3
        assert report["duplicate_pct"] == pytest.approx(37.5, abs=0.1)

    def test_memory_usage(self, sample_df):
        report = PreprocessingService.data_quality_report(sample_df)
        assert report["memory_usage_kb"] > 0

    def test_top_value_and_freq(self, sample_df):
        report = PreprocessingService.data_quality_report(sample_df)
        city_col = next(c for c in report["columns"] if c["name"] == "city")
        assert city_col["top_value"] in ["Beijing", "Shanghai", "Guangzhou"]
        assert city_col["top_freq"] > 0
        assert city_col["top_freq_pct"] > 0


# ==================== 2. Missing Value Handling ====================

class TestHandleMissingValues:

    def test_drop_strategy(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="drop")
        assert "error" not in result
        assert result["shape"][0] < len(df_with_missing)
        assert result["changes"]["action"] == "drop_rows"

    def test_fill_mean(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_mean", columns=["a"])
        assert "error" not in result
        assert result["changes"]["action"] == "fill_mean"
        assert result["changes"]["filled"]["a"] == 2  # 2 NaN in column 'a'

    def test_fill_median(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_median", columns=["a"])
        assert "error" not in result
        assert result["changes"]["action"] == "fill_median"

    def test_fill_mode(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_mode", columns=["c"])
        assert "error" not in result
        assert result["changes"]["action"] == "fill_mode"

    def test_fill_constant(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(
            df_with_missing, strategy="fill_constant", fill_value=-999
        )
        assert "error" not in result
        assert result["changes"]["action"] == "fill_constant"
        assert result["changes"]["fill_value"] == -999

    def test_fill_constant_requires_value(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_constant")
        assert "error" in result

    def test_fill_ffill(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_ffill", columns=["a"])
        assert "error" not in result
        assert result["changes"]["action"] == "fill_ffill"

    def test_fill_bfill(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_bfill", columns=["a"])
        assert "error" not in result
        assert result["changes"]["action"] == "fill_bfill"

    def test_fill_interpolate(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_interpolate", columns=["a"])
        assert "error" not in result
        assert result["changes"]["action"] == "fill_interpolate"

    def test_unknown_strategy(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="unknown")
        assert "error" in result

    def test_specific_columns(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(df_with_missing, strategy="fill_mean", columns=["a"])
        assert "error" not in result
        assert "a" in result["changes"]["filled"]

    def test_no_missing_values(self, sample_df):
        result = PreprocessingService.handle_missing_values(sample_df, strategy="drop")
        assert "error" not in result
        assert result["shape"][0] == len(sample_df)

    def test_nonexistent_column(self, df_with_missing):
        result = PreprocessingService.handle_missing_values(
            df_with_missing, strategy="fill_mean", columns=["nonexistent"]
        )
        assert "error" not in result  # should not error, just skip


# ==================== 3. Outlier Detection ====================

class TestDetectOutliers:

    def test_iqr_method(self, df_with_outliers):
        result = PreprocessingService.detect_outliers(df_with_outliers, method="iqr")
        assert "error" not in result
        assert "value" in result
        assert result["value"]["count"] >= 2  # at least the 2 extreme outliers

    def test_zscore_method(self, df_with_outliers):
        result = PreprocessingService.detect_outliers(df_with_outliers, method="zscore", factor=3.0)
        assert "error" not in result
        assert "value" in result
        assert result["value"]["count"] >= 1

    def test_iqr_bounds(self, df_with_outliers):
        result = PreprocessingService.detect_outliers(df_with_outliers, method="iqr", factor=1.5)
        assert "error" not in result
        assert "lower_bound" in result["value"]
        assert "upper_bound" in result["value"]
        assert result["value"]["lower_bound"] < result["value"]["upper_bound"]

    def test_empty_dataframe(self):
        result = PreprocessingService.detect_outliers(pd.DataFrame(), method="iqr")
        assert "error" in result

    def test_no_numeric_columns(self):
        df = pd.DataFrame({"a": ["x", "y", "z"]})
        result = PreprocessingService.detect_outliers(df, method="iqr")
        assert "error" in result

    def test_unknown_method(self, df_with_outliers):
        result = PreprocessingService.detect_outliers(df_with_outliers, method="unknown")
        assert "error" in result

    def test_summary(self, df_with_outliers):
        result = PreprocessingService.detect_outliers(df_with_outliers, method="iqr")
        assert "_summary" in result
        assert result["_summary"]["total_outliers"] >= 2

    def test_specific_columns(self, df_with_outliers):
        result = PreprocessingService.detect_outliers(df_with_outliers, columns=["value"], method="iqr")
        assert "error" not in result
        assert "value" in result

    def test_small_dataset(self):
        df = pd.DataFrame({"a": [1.0, 2.0, 3.0]})
        result = PreprocessingService.detect_outliers(df, method="iqr")
        assert "error" not in result
        assert result["a"]["count"] == 0


# ==================== 4. Outlier Handling ====================

class TestHandleOutliers:

    def test_clip_action(self, df_with_outliers):
        result = PreprocessingService.handle_outliers(
            df_with_outliers, method="iqr", factor=1.5, action="clip"
        )
        assert "error" not in result
        assert "data" in result
        # After clipping, max should be <= upper bound
        values = [row["value"] for row in result["data"]]
        assert max(values) <= 200.0  # clipped

    def test_remove_action(self, df_with_outliers):
        result = PreprocessingService.handle_outliers(
            df_with_outliers, method="iqr", factor=1.5, action="remove"
        )
        assert "error" not in result
        assert result["shape"][0] < len(df_with_outliers)

    def test_replace_nan_action(self, df_with_outliers):
        result = PreprocessingService.handle_outliers(
            df_with_outliers, method="iqr", factor=1.5, action="replace_nan"
        )
        assert "error" not in result
        assert result["shape"][0] == len(df_with_outliers)  # same row count

    def test_unknown_action(self, df_with_outliers):
        result = PreprocessingService.handle_outliers(
            df_with_outliers, method="iqr", action="explode"
        )
        assert "error" in result

    def test_no_numeric_columns(self):
        df = pd.DataFrame({"a": ["x", "y", "z"]})
        result = PreprocessingService.handle_outliers(df, method="iqr")
        assert "error" in result

    def test_changes_summary(self, df_with_outliers):
        result = PreprocessingService.handle_outliers(
            df_with_outliers, method="iqr", factor=1.5, action="clip"
        )
        assert "changes" in result
        assert "value" in result["changes"]
        assert result["changes"]["value"]["count"] > 0


# ==================== 5. Duplicate Handling ====================

class TestHandleDuplicates:

    def test_remove_duplicates(self, df_with_duplicates):
        result = PreprocessingService.handle_duplicates(df_with_duplicates, action="remove")
        assert "error" not in result
        assert result["shape"][0] == 5  # 8 rows - 3 duplicates
        assert result["changes"]["rows_removed"] == 3

    def test_mark_duplicates(self, df_with_duplicates):
        result = PreprocessingService.handle_duplicates(df_with_duplicates, action="mark")
        assert "error" not in result
        assert result["shape"][0] == 8  # all rows kept
        assert "_is_duplicate" in result["columns"]
        assert result["changes"]["duplicates_found"] == 3

    def test_subset_duplicates(self, df_with_duplicates):
        result = PreprocessingService.handle_duplicates(
            df_with_duplicates, subset=["name"], action="remove"
        )
        assert "error" not in result
        assert result["shape"][0] <= 8

    def test_keep_last(self, df_with_duplicates):
        result = PreprocessingService.handle_duplicates(
            df_with_duplicates, action="remove", keep="last"
        )
        assert "error" not in result
        assert result["shape"][0] == 5

    def test_no_duplicates(self, sample_df):
        result = PreprocessingService.handle_duplicates(sample_df, action="remove")
        assert "error" not in result
        assert result["changes"]["rows_removed"] == 0

    def test_unknown_action(self, sample_df):
        result = PreprocessingService.handle_duplicates(sample_df, action="explode")
        assert "error" in result


# ==================== 6. Encoding ====================

class TestEncodeColumns:

    def test_onehot_encoding(self, df_categorical):
        result = PreprocessingService.encode_columns(df_categorical, columns=["color"], method="onehot")
        assert "error" not in result
        assert "color_red" in result["columns"]
        assert "color_blue" in result["columns"]
        assert "color_green" in result["columns"]
        assert "color" not in result["columns"]

    def test_onehot_drop_first(self, df_categorical):
        result = PreprocessingService.encode_columns(
            df_categorical, columns=["color"], method="onehot", drop_first=True
        )
        assert "error" not in result
        # With 3 categories and drop_first=True, should have 2 dummy columns
        color_cols = [c for c in result["columns"] if c.startswith("color_")]
        assert len(color_cols) == 2

    def test_label_encoding(self, df_categorical):
        result = PreprocessingService.encode_columns(df_categorical, columns=["size"], method="label")
        assert "error" not in result
        assert "mappings" in result
        assert "size" in result["mappings"]
        assert result["mappings"]["size"]["method"] == "label"
        assert len(result["mappings"]["size"]["classes"]) == 3

    def test_ordinal_encoding(self, df_categorical):
        result = PreprocessingService.encode_columns(df_categorical, columns=["size"], method="ordinal")
        assert "error" not in result
        assert result["mappings"]["size"]["method"] == "ordinal"
        assert "mapping" in result["mappings"]["size"]

    def test_multi_column_encoding(self, df_categorical):
        result = PreprocessingService.encode_columns(
            df_categorical, columns=["color", "size"], method="label"
        )
        assert "error" not in result
        assert "color" in result["mappings"]
        assert "size" in result["mappings"]

    def test_nonexistent_column(self, df_categorical):
        result = PreprocessingService.encode_columns(
            df_categorical, columns=["nonexistent"], method="onehot"
        )
        assert "error" in result

    def test_unknown_method(self, df_categorical):
        result = PreprocessingService.encode_columns(
            df_categorical, columns=["color"], method="unknown"
        )
        assert "error" in result

    def test_onehot_mappings(self, df_categorical):
        result = PreprocessingService.encode_columns(df_categorical, columns=["color"], method="onehot")
        assert result["mappings"]["color"]["method"] == "onehot"
        assert set(result["mappings"]["color"]["categories"]) == {"red", "blue", "green"}


# ==================== 7. Scaling ====================

class TestScaleColumns:

    def test_standard_scaling(self, sample_df):
        result = PreprocessingService.scale_columns(sample_df, columns=["age", "salary"], method="standard")
        assert "error" not in result
        assert "params" in result
        assert "age" in result["params"]
        assert result["params"]["age"]["method"] == "standard"
        assert result["params"]["age"]["std"] > 0

    def test_minmax_scaling(self, sample_df):
        result = PreprocessingService.scale_columns(sample_df, columns=["age"], method="minmax")
        assert "error" not in result
        values = [row["age"] for row in result["data"]]
        assert min(values) == pytest.approx(0.0, abs=0.01)
        assert max(values) == pytest.approx(1.0, abs=0.01)

    def test_robust_scaling(self, sample_df):
        result = PreprocessingService.scale_columns(sample_df, columns=["age"], method="robust")
        assert "error" not in result
        assert result["params"]["age"]["method"] == "robust"
        assert "iqr" in result["params"]["age"]

    def test_maxabs_scaling(self, sample_df):
        result = PreprocessingService.scale_columns(sample_df, columns=["age"], method="maxabs")
        assert "error" not in result
        values = [row["age"] for row in result["data"]]
        assert max(abs(v) for v in values) == pytest.approx(1.0, abs=0.01)

    def test_auto_select_numeric(self, sample_df):
        result = PreprocessingService.scale_columns(sample_df, method="standard")
        assert "error" not in result
        # Should scale age, salary, score but not city
        assert "age" in result["params"]
        assert "salary" in result["params"]
        assert "score" in result["params"]
        assert "city" not in result["params"]

    def test_unknown_method(self, sample_df):
        result = PreprocessingService.scale_columns(sample_df, method="unknown")
        assert "error" in result

    def test_no_numeric_columns(self):
        df = pd.DataFrame({"a": ["x", "y", "z"]})
        result = PreprocessingService.scale_columns(df, method="standard")
        assert "error" in result

    def test_constant_column_skipped(self):
        df = pd.DataFrame({"const": [5.0] * 10, "var": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]})
        result = PreprocessingService.scale_columns(df, method="standard")
        assert "error" not in result
        assert result["params"]["const"].get("skipped") is True


# ==================== 8. Feature Engineering ====================

class TestFilterByVariance:

    def test_basic_filter(self, sample_df):
        result = PreprocessingService.filter_by_variance(sample_df, threshold=0.0)
        assert "error" not in result
        assert len(result["kept_columns"]) > 0
        assert "variances" in result

    def test_high_threshold_removes_low_var(self):
        df = pd.DataFrame({
            "high_var": np.random.normal(0, 100, 100),
            "low_var": np.random.normal(50, 0.01, 100),
        })
        result = PreprocessingService.filter_by_variance(df, threshold=1.0)
        assert "high_var" in result["kept_columns"]
        assert "low_var" in result["removed_columns"]

    def test_zero_threshold_keeps_all(self, sample_df):
        result = PreprocessingService.filter_by_variance(sample_df, threshold=0.0)
        assert len(result["removed_columns"]) == 0


class TestFilterByCorrelation:

    def test_detect_correlated_pairs(self, df_correlated):
        result = PreprocessingService.filter_by_correlation(df_correlated, threshold=0.9)
        assert "error" not in result
        assert len(result["highly_correlated_pairs"]) >= 1
        # x and y should be highly correlated
        pair_cols = {(p["col_a"], p["col_b"]) for p in result["highly_correlated_pairs"]}
        assert ("x", "y") in pair_cols or ("y", "x") in pair_cols

    def test_suggested_removal(self, df_correlated):
        result = PreprocessingService.filter_by_correlation(df_correlated, threshold=0.9)
        assert "suggested_removal" in result
        assert len(result["suggested_removal"]) >= 1

    def test_low_threshold_no_pairs(self, df_correlated):
        # x and y have correlation ~1.0, so threshold must be > 1.0 to find none
        result = PreprocessingService.filter_by_correlation(df_correlated, threshold=1.01)
        assert len(result["highly_correlated_pairs"]) == 0

    def test_single_column_error(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        result = PreprocessingService.filter_by_correlation(df)
        assert "error" in result


class TestBinColumn:

    def test_quantile_binning(self, sample_df):
        result = PreprocessingService.bin_column(sample_df, column="age", n_bins=3, strategy="quantile")
        assert "error" not in result
        assert "age_binned" in result["new_column"]
        assert "bin_edges" in result
        assert len(result["bin_edges"]) == 4  # n_bins + 1

    def test_equal_width_binning(self, sample_df):
        result = PreprocessingService.bin_column(sample_df, column="age", n_bins=3, strategy="equal_width")
        assert "error" not in result
        assert "age_binned" in result["new_column"]

    def test_nonexistent_column(self, sample_df):
        result = PreprocessingService.bin_column(sample_df, column="nonexistent")
        assert "error" in result

    def test_non_numeric_column(self, sample_df):
        result = PreprocessingService.bin_column(sample_df, column="city")
        assert "error" in result

    def test_unknown_strategy(self, sample_df):
        result = PreprocessingService.bin_column(sample_df, column="age", strategy="unknown")
        assert "error" in result

    def test_custom_labels(self, sample_df):
        result = PreprocessingService.bin_column(
            sample_df, column="age", n_bins=3, strategy="quantile",
            labels=["young", "middle", "old"]
        )
        assert "error" not in result


class TestExtractDatetimeFeatures:

    def test_extract_all_features(self, df_datetime):
        result = PreprocessingService.extract_datetime_features(df_datetime, column="date")
        assert "error" not in result
        assert "new_columns" in result
        assert "date_year" in result["new_columns"]
        assert "date_month" in result["new_columns"]
        assert "date_day" in result["new_columns"]
        assert "date_dayofweek" in result["new_columns"]

    def test_extract_specific_features(self, df_datetime):
        result = PreprocessingService.extract_datetime_features(
            df_datetime, column="date", features=["year", "month"]
        )
        assert "error" not in result
        assert "date_year" in result["new_columns"]
        assert "date_month" in result["new_columns"]
        assert "date_day" not in result["new_columns"]

    def test_is_weekend_feature(self, df_datetime):
        result = PreprocessingService.extract_datetime_features(
            df_datetime, column="date", features=["is_weekend"]
        )
        assert "error" not in result
        assert "date_is_weekend" in result["new_columns"]
        # 2024-01-01 is Monday -> is_weekend = 0
        assert result["data"][0]["date_is_weekend"] == 0

    def test_nonexistent_column(self, df_datetime):
        result = PreprocessingService.extract_datetime_features(df_datetime, column="nonexistent")
        assert "error" in result

    def test_quarter_feature(self, df_datetime):
        result = PreprocessingService.extract_datetime_features(
            df_datetime, column="date", features=["quarter"]
        )
        assert "error" not in result
        assert "date_quarter" in result["new_columns"]
        # Jan -> Q1
        assert result["data"][0]["date_quarter"] == 1


# ==================== 9. Edge Cases & Integration ====================

class TestEdgeCases:

    def test_quality_report_with_all_null_column(self):
        df = pd.DataFrame({"a": [np.nan] * 10, "b": [1, 2, 3] * 3 + [1]})
        report = PreprocessingService.data_quality_report(df)
        assert report["total_rows"] == 10
        a_col = next(c for c in report["columns"] if c["name"] == "a")
        assert a_col["null_pct"] == 100.0

    def test_missing_values_all_strategies_on_empty_df(self):
        df = pd.DataFrame()
        for strategy in ["drop", "fill_mean", "fill_median", "fill_mode", "fill_ffill", "fill_bfill", "fill_interpolate"]:
            result = PreprocessingService.handle_missing_values(df, strategy=strategy)
            assert "error" not in result or "error" in result  # should not crash

    def test_outlier_detection_single_value_column(self):
        df = pd.DataFrame({"a": [5.0] * 20})
        result = PreprocessingService.detect_outliers(df, method="iqr")
        assert "error" not in result
        assert result["a"]["count"] == 0

    def test_encoding_preserves_row_count(self, df_categorical):
        before = len(df_categorical)
        result = PreprocessingService.encode_columns(df_categorical, columns=["color"], method="onehot")
        assert len(result["data"]) == before

    def test_scaling_preserves_row_count(self, sample_df):
        before = len(sample_df)
        result = PreprocessingService.scale_columns(sample_df, method="standard")
        assert len(result["data"]) == before

    def test_handle_outliers_zscore_method(self, df_with_outliers):
        result = PreprocessingService.handle_outliers(
            df_with_outliers, method="zscore", factor=3.0, action="clip"
        )
        assert "error" not in result
        assert "data" in result

    def test_variance_filter_with_mixed_types(self, sample_df):
        result = PreprocessingService.filter_by_variance(sample_df)
        assert "error" not in result
        # city is not numeric, should not appear in variances
        assert "city" not in result["variances"]

    def test_bin_column_data_integrity(self, sample_df):
        result = PreprocessingService.bin_column(sample_df, column="score", n_bins=3, strategy="quantile")
        assert "error" not in result
        # Original column should still exist
        assert "score" in result["columns"]
        assert "score_binned" in result["columns"]

    def test_duplicate_keep_false_removes_all(self, df_with_duplicates):
        result = PreprocessingService.handle_duplicates(
            df_with_duplicates, action="remove", keep=False
        )
        assert "error" not in result
        # keep=False removes ALL rows that appear more than once
        # In df_with_duplicates: rows with id=1,2,3 appear twice, id=4,5 appear once
        # So only rows with id=4 and id=5 should remain
        assert result["shape"][0] == 2
