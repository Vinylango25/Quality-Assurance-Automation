"""
Evaluation insights routes — failed questions, struggling agents, AI insights (mock).
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case
from typing import Optional, Dict, List, Any
from datetime import datetime
from pydantic import BaseModel

from central_db.models import get_db, QASession, Evaluation

router = APIRouter()


class EvaluationInsightRequest(BaseModel):
    filters: Dict[str, Any]
    failed_questions: List[Dict[str, Any]] = []
    struggling_agents: List[Dict[str, Any]] = []
    session_stats: Dict[str, Any] = {}


class EvaluationInsightResponse(BaseModel):
    insights: List[Dict[str, str]]
    summary: str
    recommendations: List[str]


@router.get("/failed-questions")
async def get_failed_questions(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(10),
    db: Session = Depends(get_db),
):
    q = db.query(
        Evaluation.question_id, Evaluation.question_title, Evaluation.question_text,
        Evaluation.question_type,
        func.count(Evaluation.id).label("total_evaluations"),
        func.sum(case((Evaluation.passed.is_(False), 1), else_=0)).label("times_failed"),
        func.avg(Evaluation.score).label("avg_score"),
        func.count(func.distinct(QASession.agent_name)).label("agents_affected"),
    ).join(QASession, Evaluation.session_id == QASession.id)
    if agent_name:
        q = q.filter(QASession.agent_name == agent_name)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    results = q.group_by(Evaluation.question_id, Evaluation.question_title, Evaluation.question_text, Evaluation.question_type).all()
    data = []
    for r in results:
        fail_rate = (r.times_failed / r.total_evaluations * 100) if r.total_evaluations else 0
        data.append({
            "question_id": r.question_id, "question_title": r.question_title,
            "question_text": r.question_text, "question_type": r.question_type,
            "total_evaluations": r.total_evaluations, "times_failed": r.times_failed,
            "fail_rate": round(fail_rate, 2), "avg_score": round(float(r.avg_score or 0), 3),
            "agents_affected": r.agents_affected,
        })
    data.sort(key=lambda x: x["fail_rate"], reverse=True)
    return data[:limit]


@router.get("/struggling-agents")
async def get_struggling_agents(
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(10),
    db: Session = Depends(get_db),
):
    q = db.query(
        QASession.agent_name,
        func.count(func.distinct(QASession.id)).label("total_sessions"),
        func.sum(QASession.total_questions).label("total_questions"),
        func.sum(QASession.questions_passed).label("questions_passed"),
        func.avg(QASession.average_score).label("avg_score"),
    )
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    results = q.group_by(QASession.agent_name).all()
    data = []
    for r in results:
        failed = (r.total_questions or 0) - (r.questions_passed or 0)
        fail_rate = (failed / r.total_questions * 100) if r.total_questions else 0
        data.append({
            "agent_name": r.agent_name, "total_sessions": r.total_sessions,
            "total_questions": r.total_questions or 0, "questions_failed": failed,
            "fail_rate": round(fail_rate, 2), "avg_score": round(float(r.avg_score or 0), 3),
        })
    data.sort(key=lambda x: x["fail_rate"], reverse=True)
    return data[:limit]


@router.post("/generate", response_model=EvaluationInsightResponse)
async def generate_evaluation_insights(request: EvaluationInsightRequest):
    stats = request.session_stats
    total = stats.get("total_sessions", 0)
    fail_rate = stats.get("fail_rate", 0)
    severity = "critical" if fail_rate > 40 else "warning" if fail_rate > 20 else "info"
    top_q = request.failed_questions[0] if request.failed_questions else None
    top_a = request.struggling_agents[0] if request.struggling_agents else None
    insights = [
        {"type": "question", "title": "Most Failed Question",
         "description": f"'{top_q['question_title']}' has a {top_q['fail_rate']}% failure rate across {top_q['agents_affected']} agents." if top_q else "No failed questions detected.",
         "severity": severity},
        {"type": "agent", "title": "Struggling Agents",
         "description": f"{top_a['agent_name']} has the highest failure rate at {top_a['fail_rate']}%." if top_a else "All agents performing within acceptable range.",
         "severity": "warning" if top_a else "info"},
        {"type": "pattern", "title": "Compliance Pattern",
         "description": "Compliance-related questions consistently show higher failure rates. Targeted training is recommended.",
         "severity": "warning"},
    ]
    return EvaluationInsightResponse(
        insights=insights,
        summary=f"Analysis of {total} sessions shows a {fail_rate}% overall failure rate. Compliance and closing categories require the most attention.",
        recommendations=[
            "Schedule compliance training for agents with failure rates above 30%.",
            "Review call opening scripts to improve consistency.",
            "Implement weekly coaching for bottom-quartile performers.",
        ],
    )
