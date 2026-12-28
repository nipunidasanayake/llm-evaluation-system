"""Length bias analysis."""

import pandas as pd


def response_word_counts(data: pd.DataFrame) -> pd.DataFrame:
    result = data.copy()
    if "generated_response" not in result:
        return result
    result["word_count"] = result["generated_response"].fillna("").str.split().str.len()
    return result


def calculate_length_error_correlation(data: pd.DataFrame) -> float:
    result = response_word_counts(data)
    human_columns = [column for column in result if column.startswith("human_")]
    llm_columns = [column.replace("human_", "llm_") for column in human_columns]
    if not human_columns:
        return 0.0
    human = result[human_columns].mean(axis=1)
    llm = result[[column for column in llm_columns if column in result]].mean(axis=1)
    result["judge_error"] = llm - human
    if len(result) < 2:
        return 0.0
    return float(result["word_count"].corr(result["judge_error"]))


def calculate_length_bias(data: pd.DataFrame) -> float:
    if data.empty:
        return 0.0
    result = data.copy()
    human_columns = [column for column in result.columns if column.startswith("human_")]
    llm_columns = [column.replace("human_", "llm_") for column in human_columns]
    available = [(human, llm) for human, llm in zip(human_columns, llm_columns)
                 if human in result and llm in result]
    if not available:
        return 0.0

    human = result[[h for h, _ in available]].mean(axis=1)
    llm = result[[l for _, l in available]].mean(axis=1)
    result["error"] = llm - human

    long = result[result["response_type"].str.contains("long", case=False, na=False)]
    short = result[result["response_type"].str.contains("short", case=False, na=False)]
    if long.empty or short.empty:
        return 0.0
    return float(long["error"].mean() - short["error"].mean())
