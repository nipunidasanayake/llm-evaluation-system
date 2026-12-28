# LLM Evaluation System

A Streamlit application for comparing human ratings with Gemini-as-a-Judge scores. It includes a starter dataset, SQLite persistence, agreement and reliability statistics, and exploratory bias analysis.

> **Research status:** The included responses are synthetic starter examples, not outputs from a live model. The analysis pages work, but meaningful conclusions require real model responses, enough human ratings, and controlled matched variants for bias testing.

## Features

- **Overview dashboard:** paired-rating metrics, criterion averages, collection progress, and CSV export.
- **Dataset Management:** browse and filter questions/responses, import the starter CSV files, or add records.
- **Human Evaluation:** rate Accuracy, Relevance, Clarity, and Completeness from 1 to 5; save ratings under reviewer IDs.
- **LLM Evaluation:** evaluate a response with Gemini, save scores and explanations, or run the judge on unevaluated responses in a batch.
- **Statistical Analysis:** Pearson and Spearman correlations, exact and within-one-point agreement, mean absolute error, per-criterion comparisons, reviewer reliability, and disagreements.
- **Bias Detection:** inspect response length and judge error, compare errors across labeled variants, and review scored cases.

## Project architecture

The application is organized as a Streamlit presentation layer, reusable evaluation and analysis modules, and a SQLite persistence layer. The starter dataset is stored as CSV, while Gemini is called by the LLM evaluation module when a reviewer runs a judge evaluation.

```mermaid
flowchart TD
    U[Reviewer] --> UI[Streamlit application]

    subgraph Pages[Streamlit pages]
        O[Overview dashboard]
        D[Dataset Management]
        H[Human Evaluation]
        J[LLM Evaluation]
        S[Statistical Analysis]
        B[Bias Detection]
    end

    UI --> O
    UI --> D
    UI --> H
    UI --> J
    UI --> S
    UI --> B

    CSV[Starter or imported CSV files] --> D
    CSV -->|Initial load when database is empty| DB
    D -->|Questions and responses| DB[(SQLite database)]
    H -->|Reviewer scores| DB
    J -->|Saved judge scores and explanations| DB
    J <-->|Structured evaluation request| G[Gemini API]

    DB -->|Joined questions, responses, and scores| A[Database operations]
    A --> O
    A --> S
    A --> B

    S --> M[Correlation, agreement, reliability, and disagreement modules]
    B --> X[Length, confidence, and style analyses]
```

### Main components

- `app.py` provides the overview dashboard and initializes the database and starter data when needed.
- `pages/` contains the five Streamlit workflows: dataset management, human scoring, Gemini scoring, statistical analysis, and bias analysis.
- `src/database/` defines the SQLite schema and CRUD/import helpers. Questions are linked to responses; human and Gemini evaluations are linked to responses.
- `src/llm_evaluation/` builds the judge prompt, calls Gemini through the Google GenAI SDK, and validates structured scores.
- `src/analysis/` calculates correlations, agreement, reviewer reliability, and disagreements; `src/bias_detection/` calculates presentation-bias comparisons.
- `data/raw/` holds the starter CSV dataset. The SQLite database is created locally at `data/database/evaluation.db` and is excluded from Git.
- `utils/` contains shared UI styling and general helpers; `tests/` covers calculation, database, judge, and page behavior.

## Requirements

- Python 3.11 or newer
- A Gemini API key to use the LLM Evaluation page

## Setup on Windows

From the project directory, create and activate a virtual environment, then install dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell prevents environment activation, run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create a local `.env` file from the example and add your Gemini API key:

```powershell
Copy-Item .env.example .env
```

Set the value in `.env`:

```text
GEMINI_API_KEY=your_api_key_here
```

Do not commit or share `.env`. It is ignored by Git. The LLM judge uses the `google-genai` SDK and the `gemini-3.8-flash` model configured in `src/llm_evaluation/gemini_judge.py`.

## Run the application

```powershell
python -m streamlit run app.py
```

On first launch, the app initializes the SQLite database at `data/database/evaluation.db` and loads the starter CSV data if the database has no evaluation data. The local database is ignored by Git and stays on your machine.

## Typical workflow

1. In **Dataset Management**, inspect the starter data or import your own questions and responses.
2. In **Human Evaluation**, have reviewers score responses independently. Use a distinct reviewer ID for each person.
3. In **LLM Evaluation**, run Gemini on the same responses. You can evaluate a single response or use batch evaluation for the remaining responses. API availability, quotas, and cost depend on your Gemini account.
4. Review paired scores in **Statistical Analysis**. Correlation and agreement results are only informative when there are enough complete human/LLM score pairs.
5. Use **Bias Detection** after scoring controlled response variants. The current starter labels (`correct`, `incomplete`, and `incorrect`) are not the variants used by its bias comparisons.

## Bias analysis data requirements

The bias comparisons compare the difference between Gemini and human scores across response groups. They look for response types containing:

- `long` and `short` for length comparisons
- `confident` and `cautious` for confidence comparisons
- `professional` and `simple` for style comparisons

To investigate a particular bias, create matched responses for the same questions that differ only in that presentation feature, then collect both human and Gemini scores for each variant. Until both groups exist, a bias comparison can display `0.000`; this means the required groups were not found, not that the judge is unbiased. The word-count/error correlation also needs multiple scored responses to be useful.

## Importing a dataset

The Dataset Management page's **Import CSV dataset** button imports `data/raw/questions.csv` and `data/raw/responses.csv`. The required columns are:

- `questions.csv`: `question_id`, `question`
- `responses.csv`: `response_id`, `question_id`, `generated_response`

Optional question columns are `reference_answer` and `category`. Optional response columns are `model_name` and `response_type`. Keep IDs unique and make sure each response's `question_id` exists in the questions file.

The repository includes 100 starter questions across General Knowledge, Mathematics, Programming, Science, and Data Science, with 200 template-based response variants. To regenerate these CSVs:

```powershell
python -m src.data_generation.generate_responses
```

## Project layout

```text
app.py                         Streamlit overview dashboard
pages/                         Dataset, human, Gemini, statistics, and bias pages
config/                        Application and database settings
data/raw/                      Starter question and response CSV files
src/analysis/                  Agreement, correlation, reliability, disagreement
src/bias_detection/            Length, confidence, and style analyses
src/database/                  SQLite schema and data operations
src/llm_evaluation/            Gemini judge and evaluation prompt
tests/                         Unit and page-level tests
utils/                         Shared helpers, validators, and UI styling
```

## Run tests

```powershell
python -m pytest -q
```
