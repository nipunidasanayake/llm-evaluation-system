import pandas as pd
import plotly.express as px
import streamlit as st

from src.database.db_connection import initialize_database
from src.database.db_operations import get_evaluation_dataframe
from src.analysis.correlation import pearson_correlation, spearman_correlation
from src.analysis.agreement import (
    exact_agreement,
    within_one_agreement,
    mean_absolute_error,
    aggregate_human_scores,
)
from src.analysis.disagreement import find_disagreements
from src.analysis.reliability import weighted_cohen_kappa, krippendorff_alpha
from utils.ui import render_page_header

st.set_page_config(page_title="Statistical Analysis", layout="wide")
initialize_database()
render_page_header(
    "Statistical analysis",
    "Measure agreement, ranking similarity, score error, and human reviewer reliability.",
    "Evaluation studio  /  Statistics",
)

data = get_evaluation_dataframe()
human_cols = ["human_accuracy", "human_relevance", "human_clarity", "human_completeness"]
llm_cols = ["llm_accuracy", "llm_relevance", "llm_clarity", "llm_completeness"]
complete = data.dropna(subset=human_cols + llm_cols)
aggregated = aggregate_human_scores(complete)
aggregated_complete = aggregated.dropna(subset=human_cols + llm_cols)

if aggregated_complete.empty:
    st.info(
        "No responses have complete human and LLM scores yet. "
        "Collect ratings in Human Evaluation and run the judge in LLM Evaluation."
    )
else:
    human_scores = aggregated_complete[human_cols].to_numpy().flatten()
    llm_scores = aggregated_complete[llm_cols].to_numpy().flatten()
    pearson, pearson_p = pearson_correlation(human_scores, llm_scores)
    spearman, spearman_p = spearman_correlation(human_scores, llm_scores)

    with st.container(border=True):
        metrics = st.columns(5)
        metrics[0].metric("Pearson r", f"{pearson:.3f}" if pd.notna(pearson) else "N/A")
        metrics[1].metric("Spearman rho", f"{spearman:.3f}" if pd.notna(spearman) else "N/A")
        metrics[2].metric("Exact agreement", f"{exact_agreement(human_scores, llm_scores):.1f}%")
        metrics[3].metric("Within 1 point", f"{within_one_agreement(human_scores, llm_scores):.1f}%")
        metrics[4].metric("Mean absolute error", f"{mean_absolute_error(human_scores, llm_scores):.3f}")
    pearson_p_text = f"{pearson_p:.4f}" if pd.notna(pearson_p) else "N/A"
    spearman_p_text = f"{spearman_p:.4f}" if pd.notna(spearman_p) else "N/A"
    st.caption(f"Pearson p={pearson_p_text}; Spearman p={spearman_p_text}")

    st.subheader("Agreement by criterion")
    criterion_rows = []
    for criterion in ("accuracy", "relevance", "clarity", "completeness"):
        human = aggregated_complete[f"human_{criterion}"].to_numpy()
        llm = aggregated_complete[f"llm_{criterion}"].to_numpy()
        criterion_pearson, _ = pearson_correlation(human, llm)
        criterion_spearman, _ = spearman_correlation(human, llm)
        criterion_rows.append({
            "Criterion": criterion.title(),
            "Pearson r": round(criterion_pearson, 3) if pd.notna(criterion_pearson) else "N/A",
            "Spearman rho": round(criterion_spearman, 3) if pd.notna(criterion_spearman) else "N/A",
            "Agreement": round(exact_agreement(human, llm), 1),
            "Within one": round(within_one_agreement(human, llm), 1),
            "MAE": round(mean_absolute_error(human, llm), 3),
        })
    st.dataframe(pd.DataFrame(criterion_rows), width="stretch", hide_index=True)

    reviewer_scores = complete.pivot_table(
        index=["response_id", "reviewer_id"],
        values=human_cols,
        aggfunc="first",
    ).reset_index()
    reviewer_ids = list(reviewer_scores["reviewer_id"].dropna().unique())
    if len(reviewer_ids) >= 2:
        paired = reviewer_scores.pivot(
            index="response_id",
            columns="reviewer_id",
            values="human_accuracy",
        ).dropna()
        if len(paired) >= 2:
            a, b = paired.iloc[:, 0].round().astype(int), paired.iloc[:, 1].round().astype(int)
            with st.container(border=True):
                st.markdown("#### Human reviewer reliability · Accuracy")
                reliability_columns = st.columns(2)
                reliability_columns[0].metric(
                    "Weighted Cohen's Kappa", f"{weighted_cohen_kappa(a, b):.3f}"
                )
                alpha = krippendorff_alpha(paired)
                reliability_columns[1].metric("Krippendorff's Alpha", f"{alpha:.3f}")

    scatter = pd.DataFrame({"Human": human_scores, "LLM": llm_scores})
    figure = px.scatter(
        scatter,
        x="Human",
        y="LLM",
        color_discrete_sequence=["#5146e5"],
        title="Human vs. Gemini score distribution",
        range_x=[1, 5],
        range_y=[1, 5],
    )
    figure.add_shape(
        type="line", x0=1, y0=1, x1=5, y1=5,
        line=dict(color="#12b8c5", dash="dash", width=2),
    )
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        margin=dict(l=12, r=12, t=48, b=12),
    )
    st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})

    st.subheader("Disagreements")
    disagreements = find_disagreements(complete)
    if disagreements.empty:
        st.success("No score differences above the disagreement threshold were found.")
    else:
        st.dataframe(disagreements, width="stretch", hide_index=True)
