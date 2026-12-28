import streamlit as st

from config.settings import GEMINI_API_KEY
from src.database.db_connection import initialize_database
from src.database.db_operations import (
    get_responses_dataframe,
    get_llm_evaluation,
    save_llm_evaluation,
)
from src.llm_evaluation.gemini_judge import evaluate_response
from utils.ui import render_page_header

st.set_page_config(page_title="LLM Evaluation", layout="wide")
initialize_database()
render_page_header(
    "LLM-as-a-Judge",
    "Run Gemini as an independent evaluator and compare its scores with human reviews.",
    "Evaluation studio  /  Gemini judge",
)

if not GEMINI_API_KEY:
    st.warning("Set GEMINI_API_KEY in the .env file to enable automated evaluation.")

responses = get_responses_dataframe()
if responses.empty:
    st.info("No responses are available.")
else:
    with st.container(border=True):
        response_id = st.selectbox("Select a response", responses["response_id"])
        row = responses.loc[responses["response_id"] == response_id].iloc[0]
        st.markdown(f"### {row['question']}")
        st.markdown("---")
        st.write(row["generated_response"])

    existing = get_llm_evaluation(response_id)
    if existing:
        st.success("Evaluation saved")
        score_columns = st.columns(4)
        for column, criterion in zip(
            score_columns, ("accuracy", "relevance", "clarity", "completeness")
        ):
            column.metric(criterion.title(), f"{existing[criterion]} / 5")
        if existing["justification"]:
            with st.container(border=True):
                st.markdown("#### Judge rationale")
                st.write(existing["justification"])

    if st.button("Run Gemini judge", type="primary"):
        try:
            with st.spinner("Gemini is evaluating this response..."):
                result = evaluate_response(
                    row["question"], row["generated_response"], row["reference_answer"]
                )
                save_llm_evaluation(response_id, result)
            score_columns = st.columns(4)
            for column, criterion in zip(
                score_columns, ("accuracy", "relevance", "clarity", "completeness")
            ):
                column.metric(criterion.title(), f"{result[criterion]} / 5")
            if result["justification"]:
                st.write(result["justification"])
            st.success("LLM evaluation saved.")
        except Exception as exc:
            st.error(str(exc))

    with st.expander("Batch evaluation", expanded=False):
        st.caption("Evaluate every response without a saved Gemini score.")
        if st.button("Evaluate remaining responses"):
            if not GEMINI_API_KEY:
                st.error("GEMINI_API_KEY is not configured.")
            else:
                progress = st.progress(0)
                remaining = responses[
                    responses["response_id"].apply(
                        lambda value: get_llm_evaluation(value) is None
                    )
                ]
                if remaining.empty:
                    st.success("All responses already have LLM evaluations.")
                else:
                    success_count = 0
                    failure_count = 0
                    for index, (_, batch_row) in enumerate(remaining.iterrows(), start=1):
                        try:
                            batch_result = evaluate_response(
                                batch_row["question"],
                                batch_row["generated_response"],
                                batch_row["reference_answer"],
                            )
                            save_llm_evaluation(batch_row["response_id"], batch_result)
                            success_count += 1
                        except Exception as exc:
                            failure_count += 1
                            st.warning(
                                f"{batch_row['response_id']}: {type(exc).__name__}: {exc}"
                            )
                        progress.progress(index / len(remaining))
                    st.success(
                        f"Batch complete: {success_count} saved, {failure_count} failed."
                    )
