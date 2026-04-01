"""
Insights API routes — AI-generated analytics insights (mock LLM).
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from central_db.models import get_db, QASession, Evaluation

router = APIRouter()


class InsightRequest(BaseModel):
    filters: Dict[str, Any]
    summary_stats: Dict[str, Any] = {}
    score_trends: List[Dict[str, Any]] = []
    agent_performance: Optional[List[Dict[str, Any]]] = None
    question_analysis: Optional[List[Dict[str, Any]]] = None


class InsightResponse(BaseModel):
    insights: List[Dict[str, str]]
    summary: str
    recommendations: List[str]


def _safe_float(val, default=0.0):
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _mock_insights(context: dict) -> dict:
    """Generate mock insights from context data."""
    stats = context.get("summary_stats", {})
    avg = _safe_float(stats.get("avg_score"))
    pass_rate = _safe_float(stats.get("pass_rate"))
    total = int(_safe_float(stats.get("total_sessions")))

    severity = "info" if avg >= 0.8 else "warning" if avg >= 0.65 else "critical"

    insights = [
        {
            "type": "trend",
            "title": "Overall Score Trend",
            "description": f"Average score is {avg:.1%} across {total} sessions. "
                           f"Pass rate stands at {pass_rate:.1%}.",
            "severity": severity,
        },
        {
            "type": "agent",
            "title": "Agent Performance",
            "description": "Top performers are maintaining scores above 85%. "
                           "Agents below 70% should be prioritised for coaching.",
            "severity": "info",
        },
        {
            "type": "pattern",
            "title": "Question Pattern",
            "description": "Compliance-related questions show the highest failure rates. "
                           "Focus training on disclosure and verification steps.",
            "severity": "warning",
        },
    ]
    summary = (
        f"Analysis of {total} sessions shows an average score of {avg:.1%} "
        f"with a pass rate of {pass_rate:.1%}. "
        "Compliance and closing categories require the most attention."
    )
    recommendations = [
        "Schedule targeted compliance training for agents scoring below 70%.",
        "Review call opening scripts to improve consistency across campaigns.",
        "Implement weekly coaching sessions for bottom-quartile performers.",
    ]
    return {"insights": insights, "summary": summary, "recommendations": recommendations}


async def _build_context(filters: Dict[str, Any], db: Session) -> dict:
    now = datetime.utcnow()
    last_7 = now - timedelta(days=7)
    q = db.query(QASession).order_by(QASession.conversation_date.desc())
    if filters.get("agent_name"):
        q = q.filter(QASession.agent_name == filters["agent_name"])
    if filters.get("survey_id"):
        q = q.filter(QASession.survey_id == filters["survey_id"])
    sessions = q.filter(QASession.conversation_date >= last_7).all() or q.all()
    total = len(sessions)
    avg = sum(_safe_float(s.average_score) for s in sessions) / total if total else 0
    total_q = sum(_safe_float(s.total_questions) for s in sessions)
    passed_q = sum(_safe_float(s.questions_passed) for s in sessions)
    pass_rate = passed_q / total_q if total_q else 0
    return {"summary_stats": {"total_sessions": total, "avg_score": avg, "pass_rate": pass_rate}}


@router.post("/generate", response_model=InsightResponse)
async def generate_insights(request: InsightRequest, db: Session = Depends(get_db)):
    context = await _build_context(request.filters, db)
    result = _mock_insights(context)
    return InsightResponse(**result)
