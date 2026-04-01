"""
Mock LLM router — returns canned responses instead of calling a real LLM.
Swap get_mock_response() with real vLLM/Ollama calls for production use.
"""

import random

ACTIVE_ENGINE = "mock"


def get_active_engine() -> str:
    return ACTIVE_ENGINE


def get_mock_response(prompt: str) -> dict:
    """Return a plausible mock LLM evaluation response."""
    categories = {
        "Opening": ["Q01", "Q02", "Q03"],
        "Communication": ["Q04", "Q05", "Q06"],
        "Resolution": ["Q07", "Q08", "Q09", "Q10"],
        "Compliance": ["Q11", "Q12"],
        "Closing": ["Q13", "Q14", "Q15"],
    }
    evaluation_results = {}
    for cat, questions in categories.items():
        evaluation_results[cat] = [
            {
                "question": f"{qid}: Sample question text for {qid}",
                "score": round(random.uniform(0.6, 1.0), 2),
                "evidence": "Agent demonstrated the required behaviour.",
                "reasoning": "Based on transcript analysis, the agent met the criteria.",
            }
            for qid in questions
        ]
    return {
        "evaluation_results": evaluation_results,
        "overall_summary": {
            "Overall_score": round(random.uniform(0.7, 0.95), 3),
            "summary": "Agent performed well across all categories.",
        },
    }


def full_pipeline(*args, **kwargs):
    """Mock pipeline entry point."""
    return get_mock_response("")
