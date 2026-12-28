"""Tests for agreement analysis."""

from src.analysis.agreement import exact_agreement, mean_absolute_error
from src.analysis.agreement import aggregate_human_scores
import pandas as pd


def test_exact_agreement():
    assert round(exact_agreement([5, 4, 3], [5, 3, 3]), 6) == 66.666667


def test_mean_absolute_error():
    assert mean_absolute_error([5, 4, 3], [4, 4, 5]) == 1.0


def test_multiple_reviewer_aggregation():
    data = pd.DataFrame([
        {
            "response_id": "R1",
            "human_accuracy": 5,
            "human_relevance": 4,
            "human_clarity": 3,
            "human_completeness": 2,
            "llm_accuracy": 4,
            "llm_relevance": 4,
            "llm_clarity": 3,
            "llm_completeness": 2,
        },
        {
            "response_id": "R1",
            "human_accuracy": 3,
            "human_relevance": 4,
            "human_clarity": 5,
            "human_completeness": 4,
            "llm_accuracy": 4,
            "llm_relevance": 4,
            "llm_clarity": 3,
            "llm_completeness": 2,
        },
    ])
    result = aggregate_human_scores(data).iloc[0]
    assert result["human_accuracy"] == 4.0
    assert result["human_clarity"] == 4.0


def test_empty_human_aggregation_retains_schema():
    empty = pd.DataFrame(columns=[
        "response_id", "human_accuracy", "human_relevance", "human_clarity",
        "human_completeness", "llm_accuracy", "llm_relevance", "llm_clarity",
        "llm_completeness",
    ])
    aggregated = aggregate_human_scores(empty)
    assert "human_accuracy" in aggregated.columns
    assert aggregated.empty
