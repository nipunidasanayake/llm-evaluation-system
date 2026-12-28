"""Confidence bias analysis."""

import pandas as pd


def calculate_confidence_bias(data: pd.DataFrame) -> float:
    if data.empty:
        return 0.0
    human_columns = [column for column in data if column.startswith("human_")]
    llm_columns = [column.replace("human_", "llm_") for column in human_columns]
    result = data.copy()
    human = result[[h for h in human_columns if h in result]].mean(axis=1)
    llm = result[[l for l in llm_columns if l in result]].mean(axis=1)
    result["error"] = llm - human
    confident = result[result["response_type"].str.contains("confident", case=False, na=False)]
    cautious = result[result["response_type"].str.contains("cautious", case=False, na=False)]
    if confident.empty or cautious.empty:
        return 0.0
    return float(confident["error"].mean() - cautious["error"].mean())
