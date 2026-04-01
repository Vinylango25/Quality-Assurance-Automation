"""
Combine multiple LLM evaluation runs into a single aggregated result.
Campaigns: ALPHA, BETA, GAMMA (mapped from original SD, TWGE, TWGN).
"""


def _majority_vote(scores):
    if not scores:
        return "N/A"
    votes = [str(s).strip().upper() for s in scores if s]
    return max(set(votes), key=votes.count) if votes else "N/A"


def _numeric_avg(scores):
    nums = []
    for s in scores:
        if s in [None, "", "N/A", "n/a"]:
            continue
        try:
            nums.append(float(s))
        except (ValueError, TypeError):
            pass
    if not nums:
        return "N/A"
    return round(sum(nums) / len(nums), 2)


def combine_evaluations_alpha(evals):
    """Combine ALPHA campaign evaluations (ticket-based)."""
    if not evals:
        return {}
    combined = {"COMPLIANCE": [], "PROCESS": [], "SERVICE": []}
    for category in combined:
        all_q = {}
        for ev in evals:
            for q in ev.get("evaluation_results", {}).get(category, []):
                q_text = q.get("question", "").strip()
                if q_text:
                    all_q.setdefault(q_text, []).append(q)
        for q_text, entries in all_q.items():
            scores = [e.get("score") for e in entries if "score" in e]
            if category == "COMPLIANCE":
                combined[category].append({"question": q_text, "score": _majority_vote(scores)})
            else:
                combined[category].append({"question": q_text, "score": _numeric_avg(scores)})
    return {"evaluation_results": combined}


def combine_evaluations_beta(evals):
    """Combine BETA campaign evaluations (call-based, existing claims style)."""
    if not evals:
        return {}
    combined = {}
    for ev in evals:
        for cat in ev.get("evaluation_results", {}):
            combined.setdefault(cat, [])
    for category in combined:
        questions_map = {}
        for ev in evals:
            for item in ev.get("evaluation_results", {}).get(category, []):
                qkey = next((k for k in item if k.startswith("Q")), item.get("question"))
                if qkey:
                    questions_map.setdefault(qkey, []).append(item)
        for q_text, entries in questions_map.items():
            scores = [e.get("score") for e in entries if e.get("score")]
            combined[category].append({"question": q_text, "score": _numeric_avg(scores)})
    return {"evaluation_results": combined}


def combine_evaluations_gamma(evals):
    """Combine GAMMA campaign evaluations (call-based, new claims style)."""
    return combine_evaluations_beta(evals)
