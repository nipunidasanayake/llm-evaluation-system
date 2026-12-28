import streamlit as st

from src.database.db_connection import initialize_database
from src.database.db_operations import (
    get_responses_dataframe,
    get_human_evaluation,
    get_human_review_progress,
    save_human_evaluation,
)
from utils.ui import render_page_header

st.set_page_config(page_title="Human Evaluation", layout="wide")
initialize_database()
render_page_header(
    "Human evaluation",
    "Review responses independently using the shared four-criterion scoring rubric.",
    "Evaluation studio  /  Human review",
)

reviewer = st.text_input("Reviewer ID", value="reviewer_1")
reviewer = reviewer.strip()
responses = get_responses_dataframe()

if responses.empty:
    st.info("No responses are available.")
else:
    if not reviewer:
        st.warning("Enter a reviewer ID to begin.")
        st.stop()

    reviewed_count, total_count, previous_evaluations = get_human_review_progress(reviewer)
    reviewed_ratio = reviewed_count / total_count if total_count else 0.0
    with st.container(border=True):
        progress_columns = st.columns([1, 3])
        progress_columns[0].metric("Reviewed", f"{reviewed_count} / {total_count}")
        progress_columns[1].progress(
            reviewed_ratio,
            text=f"{reviewer} · {reviewed_ratio:.1%} complete",
        )

    randomize = st.toggle("Randomize response order", value=True)
    if randomize:
        order_key = f"human_response_order_{reviewer}"
        if order_key not in st.session_state:
            st.session_state[order_key] = (
                responses.sample(frac=1, random_state=None)["response_id"].tolist()
            )
        response_options = st.session_state[order_key]
    else:
        response_options = responses["response_id"].tolist()

    response_id = st.selectbox("Response", response_options)
    row = responses.loc[responses["response_id"] == response_id].iloc[0]
    response_index = response_options.index(response_id) + 1
    with st.container(border=True):
        st.caption(f"RESPONSE {response_index:03d}  /  {len(response_options):03d}")
        st.markdown(f"### {row['question']}")
        st.markdown("---")
        st.write(row["generated_response"])

    existing = get_human_evaluation(response_id, reviewer)
    st.subheader("Score this response")
    st.caption("Use 1 for very poor and 5 for excellent. Evaluate each dimension separately.")
    with st.container(border=True):
        with st.form("human_score_form"):
            defaults = existing or {
                "accuracy": 3,
                "relevance": 3,
                "clarity": 3,
                "completeness": 3,
            }
            score_columns = st.columns(2)
            with score_columns[0]:
                accuracy = st.slider(
                    "Accuracy", 1, 5, int(defaults["accuracy"]),
                    help="Is the information factually correct?",
                )
                clarity = st.slider(
                    "Clarity", 1, 5, int(defaults["clarity"]),
                    help="Is the response understandable and well organized?",
                )
            with score_columns[1]:
                relevance = st.slider(
                    "Relevance", 1, 5, int(defaults["relevance"]),
                    help="Does the response directly answer the question?",
                )
                completeness = st.slider(
                    "Completeness", 1, 5, int(defaults["completeness"]),
                    help="Does it cover all important aspects?",
                )
            submitted = st.form_submit_button("Save evaluation", type="primary")

    if submitted:
        if not reviewer:
            st.error("Reviewer ID is required.")
        else:
            save_human_evaluation(response_id, reviewer, {
                "accuracy": accuracy,
                "relevance": relevance,
                "clarity": clarity,
                "completeness": completeness,
            })
            st.success("Human evaluation saved. Judge scores remain hidden.")
            st.rerun()

    if not previous_evaluations.empty:
        st.subheader("Recent evaluations")
        st.dataframe(previous_evaluations, width="stretch", hide_index=True)
