"""
Unit tests for scikit-learn analysis methods in AnalysisService.

Covers:
  - sklearn_classification (7 algorithms)
  - sklearn_regression     (8 algorithms)
  - sklearn_clustering     (6 algorithms)
  - sklearn_dimensionality_reduction (4 algorithms)
  - sklearn_model_selection (grid search)
  - edge cases & error handling
"""

import pytest
import pandas as pd
import numpy as np
from app.services.analysis_service import AnalysisService


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def classification_df():
    """Multi-class classification dataset with 3 numeric features."""
    np.random.seed(42)
    n = 200
    return pd.DataFrame({
        "feature1": np.random.randn(n),
        "feature2": np.random.randn(n),
        "feature3": np.random.randn(n),
        "category": np.random.choice(["A", "B", "C"], n),
    })


@pytest.fixture
def regression_df():
    """Regression dataset with 3 numeric features + continuous target."""
    np.random.seed(42)
    n = 200
    return pd.DataFrame({
        "x1": np.random.randn(n),
        "x2": np.random.randn(n),
        "x3": np.random.randn(n),
        "target": np.random.randn(n) * 10 + 50,
    })


@pytest.fixture
def clustering_df():
    """4-dimensional dataset for clustering / dimensionality reduction."""
    np.random.seed(42)
    n = 200
    return pd.DataFrame({
        "dim1": np.random.randn(n),
        "dim2": np.random.randn(n),
        "dim3": np.random.randn(n),
        "dim4": np.random.randn(n),
    })


# ===================================================================
# 1. Classification tests
# ===================================================================

CLASSIFICATION_ALGOS = [
    "logistic_regression",
    "svm",
    "random_forest",
    "gradient_boosting",
    "knn",
    "naive_bayes",
    "decision_tree",
]


class TestSklearnClassification:
    """Tests for AnalysisService._sklearn_classification."""

    @pytest.mark.parametrize("algorithm", CLASSIFICATION_ALGOS)
    def test_all_algorithms_run(self, classification_df, algorithm):
        """Every classification algorithm should return results without error."""
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": algorithm,
            "test_size": 0.2,
        }
        result = AnalysisService._sklearn_classification(classification_df, config)
        assert "error" not in result, f"{algorithm}: {result.get('error')}"

    @pytest.mark.parametrize("algorithm", CLASSIFICATION_ALGOS)
    def test_result_keys(self, classification_df, algorithm):
        """Result dict must contain all expected metric keys."""
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": algorithm,
            "test_size": 0.2,
        }
        result = AnalysisService._sklearn_classification(classification_df, config)
        expected_keys = {
            "algorithm", "accuracy", "precision", "recall", "f1_score",
            "cv_mean", "cv_std", "target_column", "feature_columns",
            "n_samples", "n_features", "n_classes", "class_names",
            "train_size", "test_size",
        }
        assert expected_keys.issubset(result.keys()), (
            f"{algorithm}: missing keys {expected_keys - result.keys()}"
        )

    @pytest.mark.parametrize("algorithm", CLASSIFICATION_ALGOS)
    def test_metrics_in_valid_range(self, classification_df, algorithm):
        """Accuracy / precision / recall / f1 should be in [0, 1]."""
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": algorithm,
            "test_size": 0.2,
        }
        result = AnalysisService._sklearn_classification(classification_df, config)
        for metric in ("accuracy", "precision", "recall", "f1_score"):
            assert 0.0 <= result[metric] <= 1.0, (
                f"{algorithm}: {metric}={result[metric]} out of range"
            )

    def test_auto_feature_selection(self, classification_df):
        """When feature_columns is empty, auto-detect numeric columns."""
        config = {
            "target_column": "category",
            "feature_columns": [],
            "algorithm": "random_forest",
        }
        result = AnalysisService._sklearn_classification(classification_df, config)
        assert "error" not in result
        assert result["n_features"] == 3  # feature1, feature2, feature3

    def test_missing_target_column(self, classification_df):
        """Should return error dict when target column doesn't exist."""
        config = {
            "target_column": "nonexistent",
            "feature_columns": ["feature1"],
            "algorithm": "random_forest",
        }
        result = AnalysisService._sklearn_classification(classification_df, config)
        assert "error" in result

    def test_insufficient_data(self):
        """Should return error when fewer than 10 samples."""
        tiny_df = pd.DataFrame({
            "a": [1, 2],
            "b": [3, 4],
            "target": ["X", "Y"],
        })
        config = {"target_column": "target", "algorithm": "random_forest"}
        result = AnalysisService._sklearn_classification(tiny_df, config)
        assert "error" in result


# ===================================================================
# 2. Regression tests
# ===================================================================

REGRESSION_ALGOS = [
    "linear",
    "ridge",
    "lasso",
    "elastic_net",
    "svm",
    "random_forest",
    "gradient_boosting",
    "knn",
]


class TestSklearnRegression:
    """Tests for AnalysisService._sklearn_regression."""

    @pytest.mark.parametrize("algorithm", REGRESSION_ALGOS)
    def test_all_algorithms_run(self, regression_df, algorithm):
        config = {
            "target_column": "target",
            "feature_columns": ["x1", "x2", "x3"],
            "algorithm": algorithm,
            "test_size": 0.2,
        }
        result = AnalysisService._sklearn_regression(regression_df, config)
        assert "error" not in result, f"{algorithm}: {result.get('error')}"

    @pytest.mark.parametrize("algorithm", REGRESSION_ALGOS)
    def test_result_keys(self, regression_df, algorithm):
        config = {
            "target_column": "target",
            "feature_columns": ["x1", "x2", "x3"],
            "algorithm": algorithm,
            "test_size": 0.2,
        }
        result = AnalysisService._sklearn_regression(regression_df, config)
        expected_keys = {
            "algorithm", "r2_score", "mse", "rmse",
            "cv_mean", "cv_std", "target_column", "feature_columns",
            "n_samples", "n_features", "train_size", "test_size",
        }
        assert expected_keys.issubset(result.keys())

    @pytest.mark.parametrize("algorithm", REGRESSION_ALGOS)
    def test_rmse_non_negative(self, regression_df, algorithm):
        config = {
            "target_column": "target",
            "feature_columns": ["x1", "x2", "x3"],
            "algorithm": algorithm,
            "test_size": 0.2,
        }
        result = AnalysisService._sklearn_regression(regression_df, config)
        assert result["rmse"] >= 0
        assert result["mse"] >= 0

    def test_feature_importance_present_for_tree_models(self, regression_df):
        """Tree-based models should expose feature_importance."""
        config = {
            "target_column": "target",
            "feature_columns": ["x1", "x2", "x3"],
            "algorithm": "random_forest",
        }
        result = AnalysisService._sklearn_regression(regression_df, config)
        assert result.get("feature_importance") is not None
        assert len(result["feature_importance"]) == 3

    def test_missing_target_column(self, regression_df):
        config = {"target_column": "nonexistent", "algorithm": "linear"}
        result = AnalysisService._sklearn_regression(regression_df, config)
        assert "error" in result


# ===================================================================
# 3. Clustering tests
# ===================================================================

CLUSTERING_ALGOS = [
    "kmeans",
    "dbscan",
    "agglomerative",
    "mean_shift",
    "spectral",
    "gmm",
]


class TestSklearnClustering:
    """Tests for AnalysisService._sklearn_clustering."""

    @pytest.mark.parametrize("algorithm", CLUSTERING_ALGOS)
    def test_all_algorithms_run(self, clustering_df, algorithm):
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": algorithm,
            "n_clusters": 3,
        }
        result = AnalysisService._sklearn_clustering(clustering_df, config)
        assert "error" not in result, f"{algorithm}: {result.get('error')}"

    @pytest.mark.parametrize("algorithm", CLUSTERING_ALGOS)
    def test_result_keys(self, clustering_df, algorithm):
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": algorithm,
            "n_clusters": 3,
        }
        result = AnalysisService._sklearn_clustering(clustering_df, config)
        expected_keys = {
            "algorithm", "n_clusters", "cluster_counts", "labels",
            "feature_columns", "n_samples",
        }
        assert expected_keys.issubset(result.keys())

    def test_kmeans_cluster_count(self, clustering_df):
        """KMeans should find exactly the requested number of clusters."""
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": "kmeans",
            "n_clusters": 4,
        }
        result = AnalysisService._sklearn_clustering(clustering_df, config)
        assert result["n_clusters"] == 4
        assert sum(result["cluster_counts"]) == result["n_samples"]

    def test_labels_length_matches_samples(self, clustering_df):
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": "kmeans",
            "n_clusters": 3,
        }
        result = AnalysisService._sklearn_clustering(clustering_df, config)
        assert len(result["labels"]) == result["n_samples"]

    def test_insufficient_data(self):
        tiny_df = pd.DataFrame({"a": [1], "b": [2]})
        config = {"algorithm": "kmeans", "n_clusters": 2}
        result = AnalysisService._sklearn_clustering(tiny_df, config)
        assert "error" in result


# ===================================================================
# 4. Dimensionality Reduction tests
# ===================================================================

DIMRED_ALGOS = [
    "pca",
    "tsne",
    "svd",
    "nmf",
]


class TestSklearnDimensionalityReduction:
    """Tests for AnalysisService._sklearn_dimensionality_reduction."""

    @pytest.mark.parametrize("algorithm", DIMRED_ALGOS)
    def test_all_algorithms_run(self, clustering_df, algorithm):
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": algorithm,
            "n_components": 2,
        }
        result = AnalysisService._sklearn_dimensionality_reduction(clustering_df, config)
        assert "error" not in result, f"{algorithm}: {result.get('error')}"

    @pytest.mark.parametrize("algorithm", DIMRED_ALGOS)
    def test_result_keys(self, clustering_df, algorithm):
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": algorithm,
            "n_components": 2,
        }
        result = AnalysisService._sklearn_dimensionality_reduction(clustering_df, config)
        expected_keys = {
            "algorithm", "n_components", "original_dimensions",
            "transformed_shape", "feature_columns", "transformed_data",
        }
        assert expected_keys.issubset(result.keys())

    def test_pca_explained_variance(self, clustering_df):
        """PCA should return explained_variance_ratio."""
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": "pca",
            "n_components": 2,
        }
        result = AnalysisService._sklearn_dimensionality_reduction(clustering_df, config)
        assert result["explained_variance_ratio"] is not None
        assert len(result["explained_variance_ratio"]) == 2
        # Variance ratios should sum to <= 1.0 for 2 components
        assert sum(result["explained_variance_ratio"]) <= 1.0 + 1e-6

    def test_transformed_shape(self, clustering_df):
        """Output shape should be (n_samples, n_components)."""
        config = {
            "feature_columns": ["dim1", "dim2", "dim3", "dim4"],
            "algorithm": "pca",
            "n_components": 2,
        }
        result = AnalysisService._sklearn_dimensionality_reduction(clustering_df, config)
        assert result["transformed_shape"] == [200, 2]

    def test_n_components_capped(self, clustering_df):
        """n_components should not exceed min(features, samples-1)."""
        config = {
            "feature_columns": ["dim1", "dim2"],
            "algorithm": "pca",
            "n_components": 100,  # way too many
        }
        result = AnalysisService._sklearn_dimensionality_reduction(clustering_df, config)
        assert result["n_components"] <= 2  # only 2 features


# ===================================================================
# 5. Model Selection tests
# ===================================================================

class TestSklearnModelSelection:
    """Tests for AnalysisService._sklearn_model_selection."""

    def test_classification_grid_search(self, classification_df):
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": "random_forest",
            "task_type": "classification",
        }
        result = AnalysisService._sklearn_model_selection(classification_df, config)
        assert "error" not in result
        assert "best_params" in result
        assert "best_score" in result
        assert 0.0 <= result["best_score"] <= 1.0

    def test_regression_grid_search(self, regression_df):
        config = {
            "target_column": "target",
            "feature_columns": ["x1", "x2", "x3"],
            "algorithm": "random_forest",
            "task_type": "regression",
        }
        result = AnalysisService._sklearn_model_selection(regression_df, config)
        assert "error" not in result
        assert "best_params" in result

    def test_svm_grid_search(self, classification_df):
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": "svm",
            "task_type": "classification",
        }
        result = AnalysisService._sklearn_model_selection(classification_df, config)
        assert "error" not in result
        assert "C" in result["best_params"]
        assert "kernel" in result["best_params"]

    def test_cv_results_structure(self, classification_df):
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": "random_forest",
            "task_type": "classification",
        }
        result = AnalysisService._sklearn_model_selection(classification_df, config)
        cv = result["cv_results"]
        assert "mean_test_score" in cv
        assert "std_test_score" in cv
        assert "params" in cv
        assert len(cv["mean_test_score"]) > 1  # grid search has multiple combos

    def test_missing_target_column(self, classification_df):
        config = {
            "target_column": "nonexistent",
            "algorithm": "random_forest",
            "task_type": "classification",
        }
        result = AnalysisService._sklearn_model_selection(classification_df, config)
        assert "error" in result

    def test_unknown_algorithm_fallback(self, classification_df):
        """Unknown algorithm should fall back to random_forest."""
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": "nonexistent_algo",
            "task_type": "classification",
        }
        result = AnalysisService._sklearn_model_selection(classification_df, config)
        assert "error" not in result
        assert result["algorithm"] == "random_forest"


# ===================================================================
# 6. Integration: _execute_by_type routing
# ===================================================================

class TestExecuteByTypeRouting:
    """Verify that _execute_by_type correctly dispatches to sklearn methods."""

    def test_sklearn_classification_route(self, classification_df):
        config = {
            "target_column": "category",
            "feature_columns": ["feature1", "feature2", "feature3"],
            "algorithm": "random_forest",
        }
        result = AnalysisService._execute_by_type(
            "sklearn_classification", classification_df, config
        )
        assert "error" not in result
        assert "accuracy" in result

    def test_sklearn_regression_route(self, regression_df):
        config = {
            "target_column": "target",
            "feature_columns": ["x1", "x2", "x3"],
            "algorithm": "linear",
        }
        result = AnalysisService._execute_by_type(
            "sklearn_regression", regression_df, config
        )
        assert "error" not in result
        assert "r2_score" in result

    def test_sklearn_clustering_route(self, clustering_df):
        config = {"algorithm": "kmeans", "n_clusters": 3}
        result = AnalysisService._execute_by_type(
            "sklearn_clustering", clustering_df, config
        )
        assert "error" not in result
        assert "n_clusters" in result

    def test_sklearn_dimensionality_reduction_route(self, clustering_df):
        config = {"algorithm": "pca", "n_components": 2}
        result = AnalysisService._execute_by_type(
            "sklearn_dimensionality_reduction", clustering_df, config
        )
        assert "error" not in result
        assert "transformed_data" in result

    def test_sklearn_model_selection_route(self, classification_df):
        config = {
            "target_column": "category",
            "algorithm": "random_forest",
            "task_type": "classification",
        }
        result = AnalysisService._execute_by_type(
            "sklearn_model_selection", classification_df, config
        )
        assert "error" not in result
        assert "best_params" in result


# ===================================================================
# 7. Summary generation for new types
# ===================================================================

class TestGenerateSummary:
    """Verify _generate_summary returns correct text for sklearn types."""

    @pytest.mark.parametrize("atype", [
        "sklearn_classification",
        "sklearn_regression",
        "sklearn_clustering",
        "sklearn_dimensionality_reduction",
        "sklearn_model_selection",
    ])
    def test_summary_not_empty(self, atype):
        summary = AnalysisService._generate_summary(atype, {"dummy": True})
        assert summary is not None
        assert len(summary) > 0

    def test_summary_with_error(self):
        summary = AnalysisService._generate_summary("sklearn_classification", {"error": "oops"})
        assert summary == "oops"
