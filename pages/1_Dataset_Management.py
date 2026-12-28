import streamlit as st

from src.database.db_connection import initialize_database
from src.database.db_operations import get_responses_dataframe, add_question, add_response
from src.database.db_operations import import_csv_dataset
from pathlib import Path
from utils.ui import render_page_header

st.set_page_config(page_title="Dataset Management", layout="wide")
initialize_database()
render_page_header(
    "Dataset management",
    "Keep evaluation questions and model responses organized and ready for review.",
    "Evaluation studio  /  Data",
)

if "dataset_import_notice" in st.session_state:
    st.success(st.session_state.pop("dataset_import_notice"))

responses = get_responses_dataframe()
summary = st.columns(3)
summary[0].metric("Responses", len(responses))
summary[1].metric("Questions", int(responses["question_id"].nunique()) if not responses.empty else 0)
summary[2].metric("Categories", int(responses["category"].nunique()) if not responses.empty else 0)

with st.container(border=True):
    st.markdown("#### Load the starter dataset")
    st.caption("Import the questions and response CSV files stored in `data/raw`.")
    if st.button("Import CSV dataset", type="primary"):
        try:
            project_root = Path(__file__).resolve().parents[1]
            question_count, response_count = import_csv_dataset(
                project_root / "data" / "raw" / "questions.csv",
                project_root / "data" / "raw" / "responses.csv",
            )
            st.session_state["dataset_import_notice"] = (
                f"Imported {question_count} questions and {response_count} responses."
            )
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

st.subheader("Response library")
if responses.empty:
    st.info("Your dataset is empty. Import the starter CSVs or add a question and response below.")
else:
    categories = ["All categories"] + sorted(responses["category"].dropna().unique().tolist())
    selected_category = st.selectbox("Filter by category", categories)
    visible_responses = responses
    if selected_category != "All categories":
        visible_responses = responses[responses["category"] == selected_category]
    st.dataframe(visible_responses, width="stretch", hide_index=True)

with st.expander("Add a question and response", expanded=False):
    with st.form("dataset_form"):
        question_id = st.text_input("Question ID")
        question = st.text_area("Question")
        reference_answer = st.text_area("Reference answer")
        category = st.text_input("Category")
        response_id = st.text_input("Response ID")
        generated_response = st.text_area("Generated response")
        model_name = st.text_input("Model name")
        response_type = st.text_input("Response type")
        submitted = st.form_submit_button("Add to dataset", type="primary")

if submitted:
    if not all([question_id, question, response_id, generated_response]):
        st.error("Question ID, question, response ID, and generated response are required.")
    else:
        add_question(question_id, question, reference_answer, category)
        add_response(response_id, question_id, generated_response, model_name, response_type)
        st.success("Added to the dataset.")
        st.rerun()
