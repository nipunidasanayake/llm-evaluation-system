# Human Evaluation vs. LLM-as-a-Judge

## Dataset

The starter dataset contains 100 questions across General Knowledge, Mathematics,
Programming, Science, and Data Science. It contains 200 generated responses, including
correct, incomplete, and deliberately incorrect variants.

## Evaluation Method

Human reviewers independently score each response from 1 to 5 for Accuracy, Relevance,
Clarity, and Completeness. Gemini evaluates the same criteria using a structured JSON
prompt. Human scores are aggregated across reviewers before comparison with the judge.

## Statistical Analysis

The system reports:

- Pearson correlation
- Spearman correlation
- Exact agreement
- Within-one-point agreement
- Mean Absolute Error
- Weighted Cohen's Kappa for paired human reviewers
- Krippendorff's Alpha for multi-rater accuracy
- Per-criterion comparison tables

## Bias Analysis

The bias module measures:

- Length bias
- Confidence bias
- Style bias
- Association between response word count and judge error
- Matched-pair disagreements

## Limitations

- Human ratings must be collected from at least two or preferably three reviewers.
- Starter responses are basic and should be replaced or expanded for publication-quality research.
- Gemini API availability, quotas, and model changes can affect automated evaluations.
- Human ratings should be treated as a reference benchmark rather than infallible ground truth.
