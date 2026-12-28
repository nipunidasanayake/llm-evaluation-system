"""Gemini-based evaluation judge."""

import json
import re

from google import genai

from config.settings import GEMINI_API_KEY
from src.llm_evaluation.judge_prompts import JUDGE_PROMPT

JUDGE_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "accuracy": {"type": "integer"},
        "relevance": {"type": "integer"},
        "clarity": {"type": "integer"},
        "completeness": {"type": "integer"},
        "justification": {"type": "string"},
    },
    "required": [
        "accuracy",
        "relevance",
        "clarity",
        "completeness",
        "justification",
    ],
}


class JudgeConfigurationError(RuntimeError):
    pass


class JudgeResponseError(ValueError):
    pass


def parse_judge_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        match = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned, re.DOTALL | re.IGNORECASE)
        if not match:
            raise JudgeResponseError("The judge returned an incomplete JSON code block.")
        cleaned = match.group(1).strip()

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise JudgeResponseError("The judge response was not valid JSON.") from exc

    if not isinstance(result, dict):
        raise JudgeResponseError("The judge response must be a JSON object.")
    return result


def evaluate_response(question: str, generated_response: str,
                      reference_answer: str = "") -> dict:
    if not GEMINI_API_KEY:
        raise JudgeConfigurationError(
            "GEMINI_API_KEY is not configured. Add it to the .env file."
        )

    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = JUDGE_PROMPT.format(
        question=question,
        reference_answer=reference_answer or "Not provided",
        generated_response=generated_response,
    )
    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        generation_config={"temperature": 0, "thinking_level": "low"},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": JUDGE_RESPONSE_SCHEMA,
        },
        store=False,
        timeout=90,
    )

    text = getattr(response, "output_text", "").strip()
    if not text:
        raise JudgeResponseError("The judge returned an empty response.")
    result = parse_judge_json(text)

    for criterion in ("accuracy", "relevance", "clarity", "completeness"):
        if criterion not in result or isinstance(result[criterion], bool) or not isinstance(result[criterion], int):
            raise JudgeResponseError(f"Judge omitted a valid {criterion} integer score.")
        if not 1 <= result[criterion] <= 5:
            raise JudgeResponseError(f"{criterion} score must be between 1 and 5.")
    if not isinstance(result.get("justification", ""), str):
        raise JudgeResponseError("The justification must be a string.")
    return result
