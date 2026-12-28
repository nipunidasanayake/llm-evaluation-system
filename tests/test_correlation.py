"""Tests for correlation analysis."""

from src.analysis.correlation import pearson_correlation
from src.analysis.correlation import spearman_correlation


def test_perfect_positive_correlation():
    correlation, _ = pearson_correlation([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
    assert abs(correlation - 1.0) < 1e-9


def test_correlations_return_nan_for_insufficient_or_constant_scores():
    assert all(value != value for value in pearson_correlation([4], [3]))
    assert all(value != value for value in spearman_correlation([2, 2], [3, 4]))
