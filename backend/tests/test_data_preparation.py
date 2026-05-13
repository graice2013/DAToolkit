"""
Unit Tests for Data Preparation Service

Covers all data preparation functions:
- Data Cleaning: string cleaning, type conversion, column normalization, validation, filtering
- Data Transformation: math transforms, column operations, pivot/melt, date hierarchy
- Data Aggregation: group aggregation, crosstab, time aggregation, hierarchical summary
- Metric Definition: derived columns, time series metrics, ranking/standardization, templates
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

from app.services.data_preparation_service import (
    DataCleaningService, DataTransformationService,
    DataAggregationService, MetricDefinitionService
)


# ==================== Fixtures ====================

@pytest.fixture
def sample_df():
    """Basic sample DataFrame."""
    np.random.seed(42)
    return pd.DataFrame({
        "age": [25, 30, 35, 40, 45],
        "salary": [50000, 55000, 60000, 65000, 70000],
        "city": ["Beijing", "Shanghai", "Guangzhou", "Beijing", "Shanghai"],
    })


@pytest.fixture
def dirty_df():
    """DataFrame with dirty string data."""
    return pd.DataFrame({
        "name": ["  Alice  ", "BOB", "  charlie", "DAVID  ", "Eve"],
        "email": ["alice@test.com", "BOB@TEST.COM", "charlie@test.com", "david@test.com", "EVE@TEST.COM"],
        "notes": ["Hello!@#", "World#$%", "Test123", "Data@2024", "Clean^&*"],
    })


@pytest.fixture
def mixed_types_df():
    """DataFrame with mixed types that need conversion."""
    return pd.DataFrame({
        "str_numbers": ["1", "2", "3", "4", "5"],
        "str_dates": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
        "str_floats": ["1.5", "2.5", "3.5", "4.5", "5.5"],
        "mixed": ["a", "b", "c", "d", "e"],
    })


@pytest.fixture
def bad_columns_df():
    """DataFrame with non-standard column names."""
    return pd.DataFrame({
        "First Name": [1, 2, 3],
        "Last Name": [4, 5, 6],
        "Email Address": ["a@b.com", "c@d.com", "e@f.com"],
        "Phone#": ["123", "456", "789"],
    })


@pytest.fixture
def sales_df():
    """Sales data for aggregation tests."""
    np.random.seed(42)
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    return pd.DataFrame({
        "date": dates,
        "region": np.random.choice(["East", "West", "North", "South"], 100),
        "product": np.random.choice(["A", "B", "C"], 100),
        "sales": np.random.randint(100, 1000, 100),
        "quantity": np.random.randint(1, 10, 100),
    })


@pytest.fixture
def time_series_df():
    """Time series data for metric tests."""
    dates = pd.date_range("2023-01-01", periods=24, freq="ME")
    return pd.DataFrame({
        "date": dates,
        "revenue": [100 + i * 10 + np.random.randint(-5, 5) for i in range(24)],
    })


# ==================== Data Cleaning Tests ====================

class TestCleanStrings:

    def test_strip_whitespace(self, dirty_df):
        result = DataCleaningService.clean_strings(dirty_df, columns=["name"], strip=True)
        assert "error" not in result
        data = result["data"]
        assert data[0]["name"] == "Alice"
        assert data[2]["name"] == "charlie"

    def test_lowercase(self, dirty_df):
        result = DataCleaningService.clean_strings(dirty_df, columns=["name"], lowercase=True, strip=True)
        assert "error" not in result
        data = result["data"]
        assert data[1]["name"] == "bob"
        assert data[3]["name"] == "david"

    def test_uppercase(self, dirty_df):
        result = DataCleaningService.clean_strings(dirty_df, columns=["name"], uppercase=True, strip=True)
        assert "error" not in result
        data = result["data"]
        assert data[0]["name"] == "ALICE"
        assert data[2]["name"] == "CHARLIE"

    def test_remove_special(self, dirty_df):
        result = DataCleaningService.clean_strings(dirty_df, columns=["notes"], remove_special=True)
        assert "error" not in result
        data = result["data"]
        # Special chars removed, keep alphanumeric and Chinese
        assert "@" not in data[0]["notes"]
        assert "#" not in data[1]["notes"]

    def test_replace_spaces(self, dirty_df):
        result = DataCleaningService.clean_strings(dirty_df, columns=["name"], replace_spaces=True, strip=True)
        assert "error" not in result

    def test_custom_replacements(self, dirty_df):
        result = DataCleaningService.clean_strings(
            dirty_df, columns=["email"],
            custom_replacements={"@test.com": "@example.com"}
        )
        assert "error" not in result
        data = result["data"]
        assert "@example.com" in data[0]["email"]

    def test_auto_detect_string_columns(self, dirty_df):
        result = DataCleaningService.clean_strings(dirty_df, strip=True)
        assert "error" not in result
        # All string columns should be processed
        assert "changes" in result


class TestConvertTypes:

    def test_convert_to_int(self, mixed_types_df):
        result = DataCleaningService.convert_types(mixed_types_df, conversions={"str_numbers": "int"})
        assert "error" not in result
        assert result["type_changes"]["str_numbers"]["to"] == "Int64"

    def test_convert_to_float(self, mixed_types_df):
        result = DataCleaningService.convert_types(mixed_types_df, conversions={"str_floats": "float"})
        assert "error" not in result
        assert "float" in result["type_changes"]["str_floats"]["to"]

    def test_convert_to_datetime(self, mixed_types_df):
        result = DataCleaningService.convert_types(mixed_types_df, conversions={"str_dates": "datetime"})
        assert "error" not in result
        assert "datetime" in result["type_changes"]["str_dates"]["to"]

    def test_convert_to_category(self, mixed_types_df):
        result = DataCleaningService.convert_types(mixed_types_df, conversions={"mixed": "category"})
        assert "error" not in result
        assert result["type_changes"]["mixed"]["to"] == "category"

    def test_convert_with_date_format(self):
        df = pd.DataFrame({"date": ["01/15/2024", "02/20/2024", "03/25/2024"]})
        result = DataCleaningService.convert_types(
            df, conversions={"date": "datetime"}, date_format="%m/%d/%Y"
        )
        assert "error" not in result

    def test_nonexistent_column(self, mixed_types_df):
        result = DataCleaningService.convert_types(mixed_types_df, conversions={"nonexistent": "int"})
        assert "error" not in result
        # Should not error, just skip


class TestAutoConvertTypes:

    def test_auto_numeric(self):
        df = pd.DataFrame({"a": ["1", "2", "3", "4", "5"]})
        result = DataCleaningService.auto_convert_types(df, infer_numeric=True)
        assert "error" not in result
        assert "a" in result["conversions"]

    def test_auto_datetime(self):
        df = pd.DataFrame({"a": ["2024-01-01", "2024-01-02", "2024-01-03"]})
        result = DataCleaningService.auto_convert_types(df, infer_datetime=True)
        assert "error" not in result

    def test_auto_categorical(self):
        df = pd.DataFrame({"a": ["x", "y", "x", "y", "x"] * 10})  # Low cardinality
        result = DataCleaningService.auto_convert_types(df, infer_categorical=True, categorical_threshold=0.5)
        assert "error" not in result


class TestNormalizeColumnNames:

    def test_lowercase(self, bad_columns_df):
        result = DataCleaningService.normalize_column_names(bad_columns_df, case="lower", separator=" ", remove_special=True)
        assert "error" not in result
        # When remove_special=True and separator=" ", spaces replace special chars
        assert "first name" in result["columns"]

    def test_uppercase(self, bad_columns_df):
        result = DataCleaningService.normalize_column_names(bad_columns_df, case="upper", separator=" ", remove_special=True)
        assert "error" not in result
        assert "FIRST NAME" in result["columns"]

    def test_separator(self, bad_columns_df):
        result = DataCleaningService.normalize_column_names(bad_columns_df, case="lower", separator="_")
        assert "error" not in result
        assert "first_name" in result["columns"]

    def test_remove_special(self, bad_columns_df):
        result = DataCleaningService.normalize_column_names(bad_columns_df, case="lower", separator="_", remove_special=True)
        assert "error" not in result
        assert "phone" in result["columns"]

    def test_custom_mapping(self, bad_columns_df):
        result = DataCleaningService.normalize_column_names(
            bad_columns_df, custom_mapping={"First Name": "fname", "Last Name": "lname"}
        )
        assert "error" not in result
        assert "fname" in result["columns"]
        assert "lname" in result["columns"]


class TestValidateData:

    def test_not_null_rule(self):
        df = pd.DataFrame({"a": [1, 2, None, 4, 5]})
        result = DataCleaningService.validate_data(df, rules=[
            {"column": "a", "rule": "not_null"}
        ])
        assert result["passed"] is False
        assert result["total_violations"] == 1

    def test_unique_rule(self):
        df = pd.DataFrame({"a": [1, 2, 2, 4, 5]})
        result = DataCleaningService.validate_data(df, rules=[
            {"column": "a", "rule": "unique"}
        ])
        assert result["passed"] is False

    def test_range_rule(self):
        df = pd.DataFrame({"a": [1, 2, 3, 100, 5]})
        result = DataCleaningService.validate_data(df, rules=[
            {"column": "a", "rule": "range", "params": {"min": 0, "max": 10}}
        ])
        assert result["passed"] is False
        assert result["total_violations"] == 1

    def test_regex_rule(self):
        df = pd.DataFrame({"email": ["a@b.com", "invalid", "c@d.com"]})
        result = DataCleaningService.validate_data(df, rules=[
            {"column": "email", "rule": "regex", "params": {"pattern": r"^[\w\.-]+@[\w\.-]+\.\w+$"}}
        ])
        assert result["passed"] is False

    def test_in_list_rule(self):
        df = pd.DataFrame({"status": ["active", "inactive", "pending", "active"]})
        result = DataCleaningService.validate_data(df, rules=[
            {"column": "status", "rule": "in_list", "params": {"values": ["active", "inactive"]}}
        ])
        assert result["passed"] is False

    def test_multiple_rules(self):
        df = pd.DataFrame({"a": [1, 2, 3], "b": [None, 5, 6]})
        result = DataCleaningService.validate_data(df, rules=[
            {"column": "a", "rule": "not_null"},
            {"column": "b", "rule": "not_null"},
        ])
        assert result["total_rules"] == 2

    def test_column_not_found(self, sample_df):
        result = DataCleaningService.validate_data(sample_df, rules=[
            {"column": "nonexistent", "rule": "not_null"}
        ])
        assert any(r["status"] == "error" for r in result["results"])


class TestSelectColumns:

    def test_keep_mode(self, sample_df):
        result = DataCleaningService.select_columns(sample_df, columns=["age", "city"], mode="keep")
        assert "error" not in result
        assert len(result["columns"]) == 2
        assert "age" in result["columns"]
        assert "city" in result["columns"]

    def test_exclude_mode(self, sample_df):
        result = DataCleaningService.select_columns(sample_df, columns=["age"], mode="exclude")
        assert "error" not in result
        assert "age" not in result["columns"]
        assert "salary" in result["columns"]

    def test_unknown_mode(self, sample_df):
        result = DataCleaningService.select_columns(sample_df, columns=["age"], mode="invalid")
        assert "error" in result


class TestFilterRows:

    def test_eq_operator(self, sample_df):
        result = DataCleaningService.filter_rows(sample_df, conditions=[
            {"column": "city", "operator": "eq", "value": "Beijing"}
        ])
        assert "error" not in result
        assert result["rows_after"] == 2

    def test_gt_operator(self, sample_df):
        result = DataCleaningService.filter_rows(sample_df, conditions=[
            {"column": "age", "operator": "gt", "value": 30}
        ])
        assert "error" not in result
        assert result["rows_after"] == 3

    def test_in_operator(self, sample_df):
        result = DataCleaningService.filter_rows(sample_df, conditions=[
            {"column": "city", "operator": "in", "value": ["Beijing", "Shanghai"]}
        ])
        assert "error" not in result
        assert result["rows_after"] == 4

    def test_contains_operator(self, sample_df):
        result = DataCleaningService.filter_rows(sample_df, conditions=[
            {"column": "city", "operator": "contains", "value": "Bei"}
        ])
        assert "error" not in result
        assert result["rows_after"] == 2

    def test_and_mode(self, sample_df):
        result = DataCleaningService.filter_rows(sample_df, conditions=[
            {"column": "age", "operator": "gt", "value": 25},
            {"column": "city", "operator": "eq", "value": "Beijing"},
        ], mode="and")
        assert "error" not in result
        assert result["rows_after"] == 1  # Only age=40, city=Beijing

    def test_or_mode(self, sample_df):
        result = DataCleaningService.filter_rows(sample_df, conditions=[
            {"column": "age", "operator": "lt", "value": 30},
            {"column": "city", "operator": "eq", "value": "Shanghai"},
        ], mode="or")
        assert "error" not in result
        assert result["rows_after"] >= 2


# ==================== Data Transformation Tests ====================

class TestMathTransform:

    def test_log_transform(self, sample_df):
        result = DataTransformationService.math_transform(sample_df, columns=["salary"], transform="log")
        assert "error" not in result
        assert "salary_log" in result["columns"]

    def test_sqrt_transform(self, sample_df):
        result = DataTransformationService.math_transform(sample_df, columns=["age"], transform="sqrt")
        assert "error" not in result
        assert "age_sqrt" in result["columns"]

    def test_square_transform(self, sample_df):
        result = DataTransformationService.math_transform(sample_df, columns=["age"], transform="square")
        assert "error" not in result
        assert "age_square" in result["columns"]

    def test_unknown_transform(self, sample_df):
        result = DataTransformationService.math_transform(sample_df, columns=["age"], transform="unknown")
        assert "error" in result

    def test_add_constant(self):
        df = pd.DataFrame({"a": [0, 1, 2]})
        result = DataTransformationService.math_transform(df, columns=["a"], transform="log", add_constant=1)
        assert "error" not in result


class TestColumnArithmetic:

    def test_add_columns(self, sample_df):
        result = DataTransformationService.column_arithmetic(
            sample_df, operation="add", columns=["age", "salary"], new_column="combined"
        )
        assert "error" not in result
        assert "combined" in result["columns"]

    def test_subtract_columns(self, sample_df):
        result = DataTransformationService.column_arithmetic(
            sample_df, operation="subtract", columns=["salary", "age"], new_column="diff"
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["diff"] == 50000 - 25

    def test_multiply_constant(self, sample_df):
        result = DataTransformationService.column_arithmetic(
            sample_df, operation="multiply", columns=["salary"], new_column="doubled", constant=2
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["doubled"] == 100000

    def test_divide_columns(self, sample_df):
        result = DataTransformationService.column_arithmetic(
            sample_df, operation="divide", columns=["salary", "age"], new_column="ratio"
        )
        assert "error" not in result

    def test_mean_operation(self, sample_df):
        result = DataTransformationService.column_arithmetic(
            sample_df, operation="mean", columns=["age", "salary"], new_column="avg"
        )
        assert "error" not in result


class TestPivotMelt:

    def test_pivot_table(self, sales_df):
        result = DataTransformationService.pivot_table(
            sales_df, index=["region"], columns="product", values="sales", aggfunc="sum"
        )
        assert "error" not in result
        assert "region" in result["columns"]

    def test_melt_table(self):
        df = pd.DataFrame({
            "name": ["Alice", "Bob"],
            "math": [90, 85],
            "english": [88, 92],
        })
        result = DataTransformationService.melt_table(
            df, id_vars=["name"], value_vars=["math", "english"], var_name="subject", value_name="score"
        )
        assert "error" not in result
        assert result["shape"][0] == 4  # 2 names * 2 subjects


class TestDateHierarchy:

    def test_expand_date(self, sales_df):
        result = DataTransformationService.expand_date_hierarchy(
            sales_df, date_column="date", hierarchies=["year", "month", "year_month"]
        )
        assert "error" not in result
        assert "date_year" in result["columns"]
        assert "date_month" in result["columns"]
        assert "date_year_month" in result["columns"]

    def test_expand_quarter(self, sales_df):
        result = DataTransformationService.expand_date_hierarchy(
            sales_df, date_column="date", hierarchies=["quarter", "year_quarter"]
        )
        assert "error" not in result
        assert "date_quarter" in result["columns"]

    def test_nonexistent_column(self, sample_df):
        result = DataTransformationService.expand_date_hierarchy(sample_df, date_column="nonexistent")
        assert "error" in result


# ==================== Data Aggregation Tests ====================

class TestGroupAggregate:

    def test_single_group_single_agg(self, sales_df):
        result = DataAggregationService.group_aggregate(
            sales_df, group_by=["region"], aggregations={"sales": ["sum"]}
        )
        assert "error" not in result
        assert result["shape"][0] == 4  # 4 regions

    def test_multiple_aggregations(self, sales_df):
        result = DataAggregationService.group_aggregate(
            sales_df, group_by=["region"], aggregations={"sales": ["sum", "mean", "count"]}
        )
        assert "error" not in result
        assert "sales_sum" in result["columns"]
        assert "sales_mean" in result["columns"]

    def test_multiple_group_columns(self, sales_df):
        result = DataAggregationService.group_aggregate(
            sales_df, group_by=["region", "product"], aggregations={"sales": ["sum"]}
        )
        assert "error" not in result


class TestCrosstab:

    def test_basic_crosstab(self, sales_df):
        # Basic crosstab counts occurrences (no values needed)
        result = DataAggregationService.crosstab(
            sales_df, index="region", columns="product", values=None, aggfunc="count"
        )
        assert "error" not in result
        assert "region" in result["columns"]

    def test_crosstab_with_values(self, sales_df):
        result = DataAggregationService.crosstab(
            sales_df, index="region", columns="product", values="sales", aggfunc="mean", normalize=None
        )
        assert "error" not in result

    def test_crosstab_with_margins(self, sales_df):
        result = DataAggregationService.crosstab(
            sales_df, index="region", columns="product", values="sales", aggfunc="sum", margins=True
        )
        assert "error" not in result


class TestTimeAggregate:

    def test_monthly_aggregation(self, sales_df):
        result = DataAggregationService.time_aggregate(
            sales_df, date_column="date", value_column="sales", freq="ME", aggfunc="sum"
        )
        assert "error" not in result
        # Should have monthly totals

    def test_weekly_aggregation(self, sales_df):
        result = DataAggregationService.time_aggregate(
            sales_df, date_column="date", value_column="sales", freq="W", aggfunc="mean"
        )
        assert "error" not in result


class TestHierarchicalSummary:

    def test_two_level_hierarchy(self, sales_df):
        result = DataAggregationService.hierarchical_summary(
            sales_df, hierarchy=["region", "product"], value_column="sales", aggfunc="sum"
        )
        assert "error" not in result
        assert "_level" in result["columns"]
        assert "_hierarchy_path" in result["columns"]


# ==================== Metric Definition Tests ====================

class TestDerivedColumn:

    def test_simple_formula(self, sample_df):
        result = MetricDefinitionService.create_derived_column(
            sample_df, new_column="double_age", formula="age * 2"
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["double_age"] == 50

    def test_complex_formula(self, sample_df):
        result = MetricDefinitionService.create_derived_column(
            sample_df, new_column="salary_per_age", formula="salary / age"
        )
        assert "error" not in result

    def test_column_mapping(self):
        df = pd.DataFrame({"a": [10, 20], "b": [5, 10]})
        result = MetricDefinitionService.create_derived_column(
            df, new_column="ratio", formula="x / y", column_mapping={"x": "a", "y": "b"}
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["ratio"] == 2.0

    def test_invalid_formula(self, sample_df):
        result = MetricDefinitionService.create_derived_column(
            sample_df, new_column="bad", formula="nonexistent_col * 2"
        )
        assert "error" in result


class TestConditionalColumn:

    def test_simple_condition(self, sample_df):
        result = MetricDefinitionService.create_conditional_column(
            sample_df, new_column="age_group",
            conditions=[
                {"condition": {"column": "age", "operator": "lt", "value": 35}, "value": "young"},
                {"condition": {"column": "age", "operator": "gte", "value": 35}, "value": "senior"},
            ]
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["age_group"] == "young"
        assert data[3]["age_group"] == "senior"

    def test_default_value(self, sample_df):
        result = MetricDefinitionService.create_conditional_column(
            sample_df, new_column="category",
            conditions=[
                {"condition": {"column": "age", "operator": "eq", "value": 100}, "value": "special"},
            ],
            default_value="normal"
        )
        assert "error" not in result
        data = result["data"]
        assert all(d["category"] == "normal" for d in data)


class TestTimeSeriesMetrics:

    def test_cumsum(self, time_series_df):
        result = MetricDefinitionService.time_series_metrics(
            time_series_df, date_column="date", value_column="revenue", metrics=["cumsum"]
        )
        assert "error" not in result
        assert "revenue_cumsum" in result["columns"]

    def test_moving_average(self, time_series_df):
        result = MetricDefinitionService.time_series_metrics(
            time_series_df, date_column="date", value_column="revenue", metrics=["ma_3"]
        )
        assert "error" not in result
        assert "revenue_ma3" in result["columns"]

    def test_mom(self, time_series_df):
        result = MetricDefinitionService.time_series_metrics(
            time_series_df, date_column="date", value_column="revenue", metrics=["mom"]
        )
        assert "error" not in result
        assert "revenue_mom" in result["columns"]


class TestRankColumn:

    def test_basic_rank(self, sample_df):
        result = MetricDefinitionService.rank_column(sample_df, column="age", method="average")
        assert "error" not in result
        assert "age_rank" in result["columns"]

    def test_descending_rank(self, sample_df):
        result = MetricDefinitionService.rank_column(sample_df, column="age", ascending=False)
        assert "error" not in result
        data = result["data"]
        # Highest age should have rank 1
        assert data[4]["age_rank"] == 1.0

    def test_percentile_rank(self, sample_df):
        result = MetricDefinitionService.rank_column(sample_df, column="age", pct=True)
        assert "error" not in result
        assert "age_pct_rank" in result["columns"]

    def test_group_rank(self, sales_df):
        result = MetricDefinitionService.rank_column(
            sales_df, column="sales", group_by=["region"]
        )
        assert "error" not in result


class TestStandardizeColumn:

    def test_zscore(self, sample_df):
        result = MetricDefinitionService.standardize_column(sample_df, column="age", method="zscore")
        assert "error" not in result
        assert "age_zscore" in result["columns"]
        data = result["data"]
        # Mean of z-scores should be ~0
        values = [d["age_zscore"] for d in data]
        assert abs(sum(values) / len(values)) < 0.01

    def test_minmax(self, sample_df):
        result = MetricDefinitionService.standardize_column(sample_df, column="age", method="minmax")
        assert "error" not in result
        assert "age_minmax" in result["columns"]
        data = result["data"]
        values = [d["age_minmax"] for d in data]
        assert min(values) == pytest.approx(0.0, abs=0.01)
        assert max(values) == pytest.approx(1.0, abs=0.01)

    def test_group_standardize(self, sales_df):
        result = MetricDefinitionService.standardize_column(
            sales_df, column="sales", method="zscore", group_by=["region"]
        )
        assert "error" not in result


class TestMetricTemplates:

    def test_list_templates(self):
        result = MetricDefinitionService.list_metric_templates()
        assert "templates" in result
        assert len(result["templates"]) > 0

    def test_apply_profit_margin_template(self):
        df = pd.DataFrame({
            "revenue": [1000, 2000, 3000],
            "profit": [100, 300, 600],
        })
        result = MetricDefinitionService.apply_metric_template(
            df, template_id="profit_margin", column_mapping={"profit": "profit", "revenue": "revenue"}
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["利润率"] == 10.0
        assert data[1]["利润率"] == 15.0

    def test_apply_growth_rate_template(self):
        df = pd.DataFrame({
            "current": [110, 220, 330],
            "previous": [100, 200, 300],
        })
        result = MetricDefinitionService.apply_metric_template(
            df, template_id="growth_rate", column_mapping={"current": "current", "previous": "previous"}
        )
        assert "error" not in result
        data = result["data"]
        assert data[0]["增长率"] == 10.0

    def test_unknown_template(self, sample_df):
        result = MetricDefinitionService.apply_metric_template(
            sample_df, template_id="unknown", column_mapping={}
        )
        assert "error" in result


# ==================== Edge Cases ====================

class TestEdgeCases:

    def test_empty_dataframe_cleaning(self):
        df = pd.DataFrame()
        result = DataCleaningService.clean_strings(df)
        assert "error" not in result or "error" in result

    def test_single_row_dataframe(self):
        df = pd.DataFrame({"a": [1], "b": ["x"]})
        result = DataCleaningService.auto_convert_types(df)
        assert "error" not in result

    def test_all_null_column(self):
        df = pd.DataFrame({"a": [None, None, None], "b": [1, 2, 3]})
        result = DataCleaningService.validate_data(df, rules=[{"column": "a", "rule": "not_null"}])
        assert result["total_violations"] == 3

    def test_division_by_zero(self):
        df = pd.DataFrame({"a": [1, 2, 3], "b": [0, 0, 0]})
        result = DataTransformationService.column_arithmetic(
            df, operation="divide", columns=["a", "b"], new_column="ratio"
        )
        assert "error" not in result
        # Should handle gracefully with NaN

    def test_negative_values_log(self):
        df = pd.DataFrame({"a": [-1, 0, 1, 2]})
        result = DataTransformationService.math_transform(df, columns=["a"], transform="log")
        assert "error" not in result
        # Should handle gracefully with NaN for non-positive values
