"""Disagreement analysis."""

import pandas as pd


def find_disagreements(data: pd.DataFrame, threshold: int = 2) -> pd.DataFrame:
    rows = []
    criteria = ("accuracy", "relevance", "clarity", "completeness")
    for _, row in data.iterrows():
        for criterion in criteria:
            human = row.get(f"human_{criterion}")
            llm = row.get(f"llm_{criterion}")
            if pd.notna(human) and pd.notna(llm) and abs(int(human) - int(llm)) >= threshold:
                rows.append({
                    "response_id": row["response_id"],
                    "question": row["question"],
                    "criterion": criterion,
                    "human_score": int(human),
                    "llm_score": int(llm),
                    "difference": int(llm) - int(human),
                })
    return pd.DataFrame(rows)
