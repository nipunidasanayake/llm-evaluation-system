import pytest

from src.llm_evaluation.gemini_judge import (
    JudgeResponseError,
    evaluate_response,
    parse_judge_json,
)


def test_parse_judge_json_code_fence():
    text = """```json
    {"accuracy": 5, "relevance": 4, "clarity": 4, "completeness": 3, "justification": "Good"}
    ```"""
    result = parse_judge_json(text)
    assert result["accuracy"] == 5


def test_parse_judge_json_rejects_invalid_json():
    with pytest.raises(JudgeResponseError):
        parse_judge_json("not json")


def test_evaluate_response_calls_current_interactions_model(monkeypatch):
    import src.llm_evaluation.gemini_judge as judge

    calls = {}

    class FakeInteractions:
        def create(self, **kwargs):
            calls.update(kwargs)
            return type(
                "FakeInteraction",
                (),
                {
                    "output_text": (
                        '{"accuracy":5,"relevance":4,"clarity":4,'
                        '"completeness":3,"justification":"Evaluated."}'
                    )
                },
            )()

    class FakeClient:
        def __init__(self, api_key):
            calls["api_key"] = api_key
            self.interactions = FakeInteractions()

    monkeypatch.setattr(judge, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(judge.genai, "Client", FakeClient)

    result = evaluate_response("Question?", "Answer.", "Reference.")

    assert result["accuracy"] == 5
    assert calls["model"] == "gemini-3.8-flash"
    assert calls["store"] is False
    assert calls["response_format"]["mime_type"] == "application/json"
    assert calls["generation_config"]["thinking_level"] == "low"
    assert calls["timeout"] == 90
