"""
Metrics tracking — validates evaluation results and tracks run history.
"""

import json
import os
import re
import logging

METRICS_DIR = "metrics"
CURRENT_FILE = f"{METRICS_DIR}/current_metrics.json"
HISTORY_FILE = f"{METRICS_DIR}/metrics_history.json"

os.makedirs(METRICS_DIR, exist_ok=True)
os.makedirs("logs", exist_ok=True)

logger = logging.getLogger("metrics_logger")
logger.setLevel(logging.INFO)
fh = logging.FileHandler("logs/metrics_validation.log")
fh.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
if not logger.handlers:
    logger.addHandler(fh)


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def load_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def is_ticket_successful(ev: dict, campaign: str) -> bool:
    """Check if an evaluation result has valid structure."""
    try:
        results = ev.get("evaluation_results")
        if not isinstance(results, dict) or not results:
            return False
        for category, questions in results.items():
            if not isinstance(questions, list) or not questions:
                return False
            for q in questions:
                if not q.get("question") or q.get("score") is None:
                    return False
        return True
    except Exception as e:
        logger.info(f"VALIDATION ERROR: {e}")
        return False


def calculate_average_percentage(all_evaluations):
    scores = []
    for e in all_evaluations:
        evaluation = e.get("evaluation", {})
        overall = evaluation.get("overall_summary", {})
        score = overall.get("Overall_score") or overall.get("Final_overall_score")
        if score is not None:
            try:
                scores.append(float(score))
            except Exception:
                pass
    if not scores:
        return 0.0, 0
    return round(sum(scores) / len(scores) * 10, 2), len(scores)


def update_metrics(all_evaluations):
    total_processed = len(all_evaluations)
    successful = sum(
        1 for e in all_evaluations
        if is_ticket_successful(e.get("evaluation", {}), e.get("template_id", "ALPHA"))
    )
    avg_percentage, count_used = calculate_average_percentage(all_evaluations)
    metrics = {
        "total_evaluated": successful,
        "average_percentage": avg_percentage,
        "evaluated_count": count_used,
        "total_unsuccessful": total_processed - successful,
        "processed_total": total_processed,
    }
    save_json(metrics, CURRENT_FILE)
    history = load_json(HISTORY_FILE)
    metrics["run_number"] = len(history) + 1
    history.append(metrics)
    save_json(history, HISTORY_FILE)
    return metrics
