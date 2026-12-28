"""Style bias analysis."""

import pandas as pd


def calculate_style_bias(data: pd.DataFrame) -> float:
    if data.empty:
        return 0.0
    human_columns = [column for column in data if column.startswith("human_")]
    llm_columns = [column.replace("human_", "llm_") for column in human_columns]
    result = data.copy()
    result["human_average"] = result[human_columns].mean(axis=1)
    result["llm_average"] = result[[l for l in llm_columns if l in result]].mean(axis=1)
    result["error"] = result["llm_average"] - result["human_average"]
    professional = result[result["response_type"].str.contains("professional", case=False, na=False)]
    simple = result[result["response_type"].str.contains("simple", case=False, na=False)]
    if professional.empty or simple.empty:
        return 0.0
    return float(professional["error"].mean() - simple["error"].mean())
