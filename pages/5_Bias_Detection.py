import streamlit as st

from src.database.db_connection import initialize_database
from src.database.db_operations import get_evaluation_dataframe
from src.bias_detection.length_bias import calculate_length_bias
from src.bias_detection.confidence_bias import calculate_confidence_bias
from src.bias_detection.style_bias import calculate_style_bias
from src.bias_detection.length_bias import response_word_counts, calculate_length_error_correlation
from utils.ui import render_page_header

st.set_page_config(page_title="Bias Detection", layout="wide")
initialize_database()
render_page_header(
    "Bias & disagreement",
    "Look for patterns where response presentation may sway the judge's scoring.",
    "Evaluation studio  /  Bias lab",
)

data = get_evaluation_dataframe()
required = [
    "human_accuracy", "human_relevance", "human_clarity", "human_completeness",
    "llm_accuracy", "llm_relevance", "llm_clarity", "llm_completeness",
]
complete = data.dropna(subset=required)

if complete.empty:
    st.info("Add human and LLM scores before running bias analysis.")
else:
    length_bias = calculate_length_bias(complete)
    confidence_bias = calculate_confidence_bias(complete)
    style_bias = calculate_style_bias(complete)

    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        c1.metric("Length bias", f"{length_bias:+.3f}")
        c2.metric("Confidence bias", f"{confidence_bias:+.3f}")
        c3.metric("Style bias", f"{style_bias:+.3f}")
    st.caption(
        "Positive values indicate greater judge leniency for the targeted variant. "
        "Use matched pairs that differ in only one presentation feature."
    )

    st.subheader("Length and judge error")
    length_with_counts = response_word_counts(complete)
    correlation = calculate_length_error_correlation(complete)
    st.metric(
        "Word count vs. judge-error correlation",
        f"{correlation:+.3f}" if correlation == correlation else "N/A",
    )

    st.subheader("Matched question pairs")
    matched = (
        length_with_counts.groupby("question", sort=False)
        .filter(lambda group: len(group) >= 2)
        [["question", "response_id", "response_type", "generated_response",
          "word_count", "human_accuracy", "llm_accuracy"]]
    )
    if matched.empty:
        st.info("No questions currently have multiple evaluated response variants.")
    else:
        st.dataframe(matched, width="stretch", hide_index=True)

    with st.expander("All scored cases", expanded=False):
        st.dataframe(
            complete[[
                "response_id", "question", "response_type", "generated_response",
                "human_accuracy", "llm_accuracy",
            ]].sort_values(["question", "response_type"]),
            width="stretch",
            hide_index=True,
        )
