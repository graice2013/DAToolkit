"""
Unit tests for the statistical_test analysis method.

Covers:
  - All 7 test types (ttest_ind, welch_ttest, anova, mann_whitney_u,
    kruskal_wallis, chi_square, fisher_exact)
  - Auto-detection logic
  - Edge cases & error handling
  - Helper methods (Cohen's d, conclusion formatting)
  - Routing via _execute_by_type
"""

import pytest
import pandas as pd
import numpy as np
from app.services.analysis_service import AnalysisService


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def two_group_df():
    """2-group numeric dataset with a clear mean difference."""
    np.random.seed(42)
    return pd.DataFrame({
        "group": ["A"] * 50 + ["B"] * 50,
        "score": np.concatenate([np.random.normal(10, 2, 50),
                                  np.random.normal(12, 2, 50)]),
    })


@pytest.fixture
def three_group_df():
    """3-group numeric dataset."""
    np.random.seed(42)
    return pd.DataFrame({
        "group": ["X"] * 40 + ["Y"] * 40 + ["Z"] * 40,
        "value": np.concatenate([np.random.normal(5, 1, 40),
                                  np.random.normal(6, 1, 40),
                                  np.random.normal(8, 1, 40)]),
    })


@pytest.fixture
def categorical_df():
    """2 categorical columns for chi-square / Fisher test."""
    np.random.seed(42)
    return pd.DataFrame({
        "gender": np.random.choice(["M", "F"], 200),
        "smoker": np.random.choice(["Yes", "No"], 200),
    })


@pytest.fixture
def small_categorical_df():
    """Small 2×2 categorical table for Fisher's exact test."""
    return pd.DataFrame({
        "group": ["A", "A", "A", "A", "B", "B", "B", "B"],
        "outcome": [1, 0, 0, 0, 1, 1, 1, 0],
    })


# ===================================================================
# 1. Parametric tests
# ===================================================================

class TestTtestInd:
    """Independent samples t-test."""

    def test_runs_successfully(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "ttest_ind"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" not in result

    def test_result_structure(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "ttest_ind"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert result["test"] == "ttest_ind"
        assert result["statistic_type"] == "t"
        assert "p_value" in result
        assert "effect_size" in result
        assert result["effect_size_type"] == "Cohen's d"
        assert "group_descriptive" in result
        assert "conclusion" in result

    def test_p_value_valid(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "ttest_ind"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert 0.0 <= result["p_value"] <= 1.0


class TestWelchTtest:
    """Welch's t-test (unequal variances)."""

    def test_runs_successfully(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "welch_ttest"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" not in result

    def test_statistic_type(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "welch_ttest"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert result["statistic_type"] == "t (Welch)"


class TestAnova:
    """One-way ANOVA for 3+ groups."""

    def test_runs_successfully(self, three_group_df):
        config = {"group_column": "group", "value_column": "value", "test": "anova"}
        result = AnalysisService._statistical_test(three_group_df, config)
        assert "error" not in result

    def test_result_structure(self, three_group_df):
        config = {"group_column": "group", "value_column": "value", "test": "anova"}
        result = AnalysisService._statistical_test(three_group_df, config)
        assert result["test"] == "anova"
        assert result["statistic_type"] == "F"
        assert result["effect_size_type"] == "Eta-squared"
        assert result["n_groups"] == 3

    def test_three_group_descriptive(self, three_group_df):
        config = {"group_column": "group", "value_column": "value", "test": "anova"}
        result = AnalysisService._statistical_test(three_group_df, config)
        desc = result["group_descriptive"]
        assert set(desc.keys()) == {"X", "Y", "Z"}


# ===================================================================
# 2. Non-parametric tests
# ===================================================================

class TestMannWhitneyU:
    """Mann-Whitney U test for 2 groups."""

    def test_runs_successfully(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "mann_whitney_u"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" not in result

    def test_statistic_type(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "mann_whitney_u"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert result["statistic_type"] == "U"
        assert result["effect_size_type"] == "Rank-biserial r"


class TestKruskalWallis:
    """Kruskal-Wallis test for 3+ groups."""

    def test_runs_successfully(self, three_group_df):
        config = {"group_column": "group", "value_column": "value", "test": "kruskal_wallis"}
        result = AnalysisService._statistical_test(three_group_df, config)
        assert "error" not in result

    def test_statistic_type(self, three_group_df):
        config = {"group_column": "group", "value_column": "value", "test": "kruskal_wallis"}
        result = AnalysisService._statistical_test(three_group_df, config)
        assert result["statistic_type"] == "H"
        assert result["effect_size_type"] == "Epsilon-squared"


# ===================================================================
# 3. Categorical tests
# ===================================================================

class TestChiSquare:
    """Chi-square test of independence."""

    def test_runs_successfully(self, categorical_df):
        config = {"group_column": "gender", "value_column": "smoker", "test": "chi_square"}
        result = AnalysisService._statistical_test(categorical_df, config)
        assert "error" not in result

    def test_result_structure(self, categorical_df):
        config = {"group_column": "gender", "value_column": "smoker", "test": "chi_square"}
        result = AnalysisService._statistical_test(categorical_df, config)
        assert result["statistic_type"] == "Chi-squared"
        assert "degrees_of_freedom" in result
        assert result["effect_size_type"] == "Cramér's V"
        assert "contingency_table" in result

    def test_p_value_valid(self, categorical_df):
        config = {"group_column": "gender", "value_column": "smoker", "test": "chi_square"}
        result = AnalysisService._statistical_test(categorical_df, config)
        assert 0.0 <= result["p_value"] <= 1.0


class TestFisherExact:
    """Fisher's exact test (2×2 table)."""

    def test_runs_on_2x2(self, small_categorical_df):
        config = {"group_column": "group", "value_column": "outcome", "test": "fisher_exact"}
        result = AnalysisService._statistical_test(small_categorical_df, config)
        assert "error" not in result

    def test_statistic_type_on_2x2(self, small_categorical_df):
        config = {"group_column": "group", "value_column": "outcome", "test": "fisher_exact"}
        result = AnalysisService._statistical_test(small_categorical_df, config)
        assert result["statistic_type"] == "Odds ratio"

    def test_fallback_to_chi_square_on_larger_table(self, three_group_df):
        """Fisher on >2×2 table should auto-fallback to chi_square."""
        # Add a categorical column with 3 levels to force >2×2
        three_group_df["outcome"] = np.random.choice(["pass", "fail"], len(three_group_df))
        config = {"group_column": "group", "value_column": "outcome", "test": "fisher_exact"}
        result = AnalysisService._statistical_test(three_group_df, config)
        assert "error" not in result
        # Should have fallen back to chi_square (3×2 table)
        assert result["test"] == "chi_square"


# ===================================================================
# 4. Auto-detection
# ===================================================================

class TestAutoDetection:
    """Test automatic test selection."""

    def test_auto_two_groups_numeric(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "auto"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" not in result
        # Should pick one of: ttest_ind, welch_ttest, mann_whitney_u
        assert result["test"] in ("ttest_ind", "welch_ttest", "mann_whitney_u")

    def test_auto_three_groups_numeric(self, three_group_df):
        config = {"group_column": "group", "value_column": "value", "test": "auto"}
        result = AnalysisService._statistical_test(three_group_df, config)
        assert "error" not in result
        assert result["test"] in ("anova", "kruskal_wallis")

    def test_auto_categorical(self, categorical_df):
        config = {"group_column": "gender", "value_column": "smoker", "test": "auto"}
        result = AnalysisService._statistical_test(categorical_df, config)
        assert "error" not in result
        assert result["test"] in ("chi_square", "fisher_exact")


# ===================================================================
# 5. Error handling
# ===================================================================

class TestErrorHandling:
    """Edge cases and validation."""

    def test_missing_group_column(self, two_group_df):
        config = {"group_column": "nonexistent", "value_column": "score"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" in result

    def test_missing_value_column(self, two_group_df):
        config = {"group_column": "group", "value_column": "nonexistent"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" in result

    def test_single_group(self):
        df = pd.DataFrame({"group": ["A"] * 10, "val": np.random.randn(10)})
        config = {"group_column": "group", "value_column": "val"}
        result = AnalysisService._statistical_test(df, config)
        assert "error" in result

    def test_insufficient_data(self):
        df = pd.DataFrame({"group": ["A", "B"], "val": [1.0, 2.0]})
        config = {"group_column": "group", "value_column": "val"}
        result = AnalysisService._statistical_test(df, config)
        assert "error" in result

    def test_unsupported_test(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "nonexistent_test"}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" in result

    def test_custom_alpha(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "ttest_ind", "alpha": 0.01}
        result = AnalysisService._statistical_test(two_group_df, config)
        assert "error" not in result
        assert result["alpha"] == 0.01


# ===================================================================
# 6. Routing
# ===================================================================

class TestRouting:
    """Verify _execute_by_type dispatches correctly."""

    def test_statistical_test_route(self, two_group_df):
        config = {"group_column": "group", "value_column": "score", "test": "ttest_ind"}
        result = AnalysisService._execute_by_type("statistical_test", two_group_df, config)
        assert "error" not in result
        assert "p_value" in result


# ===================================================================
# 7. Summary
# ===================================================================

class TestSummary:
    def test_summary_no_error(self):
        summary = AnalysisService._generate_summary("statistical_test", {"p_value": 0.03})
        assert summary is not None
        assert len(summary) > 0

    def test_summary_with_error(self):
        summary = AnalysisService._generate_summary("statistical_test", {"error": "oops"})
        assert summary == "oops"


# ===================================================================
# 8. Helper methods
# ===================================================================

class TestHelperMethods:
    def test_cohens_d_positive(self):
        a = np.array([1, 2, 3, 4, 5])
        b = np.array([10, 11, 12, 13, 14])
        d = AnalysisService._cohens_d(a, b)
        assert d > 0

    def test_cohens_d_identical(self):
        a = np.array([1, 2, 3, 4, 5])
        d = AnalysisService._cohens_d(a, a)
        assert d == 0.0

    def test_cohens_d_zero_std(self):
        a = np.array([5, 5, 5, 5])
        b = np.array([10, 10, 10, 10])
        d = AnalysisService._cohens_d(a, b)
        assert d == 0.0

    def test_group_descriptive_keys(self):
        names = ["A", "B"]
        data = [np.array([1, 2, 3]), np.array([4, 5, 6, 7])]
        desc = AnalysisService._group_descriptive(names, data)
        assert set(desc.keys()) == {"A", "B"}
        for v in desc.values():
            assert set(v.keys()) == {"n", "mean", "std", "median", "min", "max"}

    def test_fmt_conclusion_significant(self):
        text = AnalysisService._fmt_conclusion(0.001, 0.05, 0.6, "Cohen's d")
        assert "显著" in text
        assert "p = 0.0010" in text

    def test_fmt_conclusion_not_significant(self):
        text = AnalysisService._fmt_conclusion(0.5, 0.05, 0.1, "Cohen's d")
        assert "不显著" in text

    def test_fmt_conclusion_effect_size_labels(self):
        # Small effect
        text_small = AnalysisService._fmt_conclusion(0.01, 0.05, 0.15, "Cohen's d")
        assert "极小" in text_small
        # Medium effect (between 0.5 and 0.8 for Cohen's d)
        text_med = AnalysisService._fmt_conclusion(0.01, 0.05, 0.65, "Cohen's d")
        assert "中等" in text_med
        # Large effect
        text_large = AnalysisService._fmt_conclusion(0.01, 0.05, 0.9, "Cohen's d")
        assert "大" in text_large

    def test_fmt_conclusion_categorical_thresholds(self):
        """Cramér's V uses different thresholds (0.1, 0.3, 0.5)."""
        text = AnalysisService._fmt_conclusion(0.01, 0.05, 0.15, "Cramér's V")
        assert "小" in text  # 0.15 is between 0.1 and 0.3
