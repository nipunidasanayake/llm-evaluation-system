"""Tests for bias detection."""

from src.analysis.reliability import weighted_cohen_kappa, krippendorff_alpha
import pandas as pd
from src.bias_detection.length_bias import calculate_length_error_correlation


def test_weighted_kappa_perfect_agreement():
    assert weighted_cohen_kappa([1, 2, 3, 4], [1, 2, 3, 4]) == 1.0


def test_krippendorff_alpha_perfect_agreement():
    ratings = pd.DataFrame([[5, 5], [4, 4], [3, 3], [2, 2]])
    assert krippendorff_alpha(ratings) == 1.0


def test_word_count_bias_correlation():
    data = pd.DataFrame({
        "generated_response": ["short", "a much longer response with extra words"],
        "human_accuracy": [5, 1],
        "llm_accuracy": [5, 4],
    })
    correlation = calculate_length_error_correlation(data)
    assert correlation > 0
