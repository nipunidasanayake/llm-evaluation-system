"""Agreement analysis."""

import numpy as np


def exact_agreement(human_scores, llm_scores) -> float:
    human = np.asarray(human_scores)
    llm = np.asarray(llm_scores)
    if len(human) == 0:
        return 0.0
    return float(np.mean(human == llm) * 100)


def within_one_agreement(human_scores, llm_scores) -> float:
    human = np.asarray(human_scores)
    llm = np.asarray(llm_scores)
    if len(human) == 0:
        return 0.0
    return float(np.mean(np.abs(human - llm) <= 1) * 100)


def mean_absolute_error(human_scores, llm_scores) -> float:
    human = np.asarray(human_scores)
    llm = np.asarray(llm_scores)
    if len(human) == 0:
        return 0.0
    return float(np.mean(np.abs(human - llm)))


def aggregate_human_scores(data):
    """Average multiple human reviewers by response and criterion."""
    criteria = ("accuracy", "relevance", "clarity", "completeness")
    columns = ["response_id"]
    for criterion in criteria:
        columns.extend((f"human_{criterion}", f"llm_{criterion}"))
    rows = []
    for response_id, group in data.groupby("response_id", sort=True):
        row = {"response_id": response_id}
        for criterion in criteria:
            human_column = f"human_{criterion}"
            llm_column = f"llm_{criterion}"
            human_values = group[human_column].dropna()
            llm_values = group[llm_column].dropna()
            if len(human_values):
                row[human_column] = float(human_values.mean())
            if len(llm_values):
                row[llm_column] = float(llm_values.mean())
        rows.append(row)
    import pandas as pd
    return pd.DataFrame(rows, columns=columns)
