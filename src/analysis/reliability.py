"""Reliability analysis."""

from sklearn.metrics import cohen_kappa_score
import pandas as pd


def weighted_cohen_kappa(rater_a, rater_b) -> float:
    if len(rater_a) == 0:
        return 0.0
    return float(cohen_kappa_score(rater_a, rater_b, weights="quadratic"))


def krippendorff_alpha(ratings: pd.DataFrame) -> float:
    """Compute ordinal Krippendorff's alpha for a raters-by-items matrix."""
    if ratings.empty or ratings.shape[1] < 2:
        return 0.0

    values = ratings.to_numpy(dtype=float)
    mask = ~pd.isna(values)
    present = values[mask]
    if present.size < 2 or len(set(present)) < 2:
        return 0.0

    levels = sorted(set(present))
    index = {value: i for i, value in enumerate(levels)}

    observed_disagreement = 0.0
    observed_pairs = 0
    for row in values:
        row_values = row[~pd.isna(row)].astype(int).tolist()
        for i in range(len(row_values)):
            for j in range(i + 1, len(row_values)):
                observed_disagreement += ((index[row_values[i]] - index[row_values[j]]) ** 2)
                observed_pairs += 1

    if observed_pairs == 0:
        return 0.0

    pairwise_disagreement = 0.0
    pair_count = 0
    for i, left in enumerate(levels):
        for j, right in enumerate(levels):
            if i != j:
                pairwise_disagreement += ((i - j) ** 2)
                pair_count += 1
    expected_disagreement = pairwise_disagreement / pair_count if pair_count else 1.0

    observed = observed_disagreement / observed_pairs
    return float(1 - (observed / expected_disagreement))
