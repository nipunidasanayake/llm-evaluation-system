"""Correlation analysis."""

import numpy as np
from scipy.stats import pearsonr, spearmanr


def pearson_correlation(human_scores, llm_scores) -> tuple:
    human = np.asarray(human_scores, dtype=float).ravel()
    llm = np.asarray(llm_scores, dtype=float).ravel()
    if len(human) != len(llm):
        raise ValueError("Human and LLM score arrays must have the same length.")
    if len(human) < 2 or np.ptp(human) == 0 or np.ptp(llm) == 0:
        return float("nan"), float("nan")
    result = pearsonr(human, llm)
    return float(result.statistic), float(result.pvalue)


def spearman_correlation(human_scores, llm_scores) -> tuple:
    human = np.asarray(human_scores, dtype=float).ravel()
    llm = np.asarray(llm_scores, dtype=float).ravel()
    if len(human) != len(llm):
        raise ValueError("Human and LLM score arrays must have the same length.")
    if len(human) < 2 or np.ptp(human) == 0 or np.ptp(llm) == 0:
        return float("nan"), float("nan")
    result = spearmanr(human, llm)
    return float(result.statistic), float(result.pvalue)
