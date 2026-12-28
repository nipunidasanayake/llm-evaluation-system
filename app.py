"""Streamlit entry point for the LLM Evaluation System."""

import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

from src.database.db_connection import initialize_database
from src.database.db_operations import import_csv_dataset, get_evaluation_dataframe
from src.analysis.correlation import pearson_correlation
from src.analysis.agreement import exact_agreement, mean_absolute_error
from utils.ui import render_page_header


st.set_page_config(page_title="LLM Evaluation System", layout="wide")
initialize_database()
project_root = Path(__file__).resolve().parent
if get_evaluation_dataframe().empty:
    import_csv_dataset(
        project_root / "data" / "raw" / "questions.csv",
        project_root / "data" / "raw" / "responses.csv",
    )

render_page_header(
   "Evaluating the Evaluator",
   "Compare human ratings with Gemini, inspect disagreements, and understand judge bias.",
   "Evaluation studio  /  Overview",
)

data = get_evaluation_dataframe()
comparison = data.dropna(subset=[
    "human_accuracy", "llm_accuracy", "human_relevance", "llm_relevance",
    "human_clarity", "llm_clarity", "human_completeness", "llm_completeness",
])

human_cols = ["human_accuracy", "human_relevance", "human_clarity", "human_completeness"]
llm_cols = ["llm_accuracy", "llm_relevance", "llm_clarity", "llm_completeness"]

if not comparison.empty:
    human_scores = comparison[human_cols].to_numpy().flatten()
    llm_scores = comparison[llm_cols].to_numpy().flatten()
else:
    human_scores = pd.Series(dtype=float)
    llm_scores = pd.Series(dtype=float)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Responses", len(data["response_id"].unique()))
col2.metric(
    "Exact match",
    f"{exact_agreement(human_scores, llm_scores):.0f}%" if len(human_scores) else "N/A",
)
pearson = pearson_correlation(human_scores, llm_scores)[0] if len(human_scores) else float("nan")
col3.metric("Pearson", f"{pearson:.2f}" if pd.notna(pearson) else "N/A")
col4.metric("MAE", f"{mean_absolute_error(human_scores, llm_scores):.2f}" if len(human_scores) else "N/A")

st.subheader("Evaluation performance")
left, right = st.columns(2)
with left:
    st.markdown("#### Average score by criterion")
    if not comparison.empty:
        comparison = comparison.copy()
        comparison["human_average"] = comparison[human_cols].mean(axis=1)
        comparison["llm_average"] = comparison[llm_cols].mean(axis=1)
        criterion_names = ["Accuracy", "Relevance", "Clarity", "Completeness"]
        criterion_averages = pd.DataFrame({
            "Criterion": criterion_names,
            "Human": [comparison[column].mean() for column in human_cols],
            "LLM": [comparison[column].mean() for column in llm_cols],
        })
        chart_data = criterion_averages.melt(
            id_vars="Criterion", var_name="Evaluator", value_name="Average score"
        )
        figure = px.bar(
            chart_data,
            x="Criterion",
            y="Average score",
            color="Evaluator",
            barmode="group",
            color_discrete_map={"Human": "#12b8c5", "LLM": "#665bff"},
            range_y=[0, 5],
        )
        figure.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(255,255,255,0)",
            plot_bgcolor="rgba(255,255,255,0)",
            margin=dict(l=12, r=12, t=22, b=12),
            legend_title_text="",
            yaxis_title="Average score (1–5)",
            xaxis_title="",
        )
        st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})
    else:
        st.info("Complete both human and Gemini evaluations to unlock comparison charts.")

with right:
    st.markdown("#### Collection progress")
    progress_columns = st.columns(2)
    progress_columns[0].metric("Human reviews", int(data["reviewer_id"].notna().sum()))
    progress_columns[1].metric(
        "Gemini runs", int(data.loc[data["llm_accuracy"].notna(), "response_id"].nunique())
    )
    progress_columns[0].metric(
        "Paired responses", int(comparison["response_id"].nunique())
    )
    progress_columns[1].metric(
        "Score pairs", len(human_scores)
    )
    st.download_button(
        "Download evaluation data",
        data.to_csv(index=False).encode("utf-8"),
        file_name="llm_evaluation_results.csv",
        mime="text/csv",
    )
