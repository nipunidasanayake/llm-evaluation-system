# LLM Evaluation System

A modular system for comparing human and LLM evaluations, measuring agreement and reliability, and detecting evaluation bias.

## Run

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Configure `GEMINI_API_KEY` in `.env` before using the LLM judge.

## Development phases

- Dataset generation: 100 questions and 200 response variants
- Human evaluation: reviewer IDs, randomization, progress, and SQLite persistence
- LLM judge: Gemini structured JSON evaluation with batch processing
- Statistical analysis: Pearson, Spearman, exact and within-one agreement, MAE
- Reliability: weighted Cohen's Kappa and Krippendorff's Alpha
- Bias analysis: length, confidence, style, and matched-pair case studies

## Testing

```powershell
python -m pytest -q
```
