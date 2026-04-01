"""
Extended QA results routes — cross-session evaluation queries with filters.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from central_db.models import get_db, QASession, Evaluation

router_ext = APIRouter()


@router_ext.get("/evaluations")
async def get_evaluations_with_filters(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    question_id: Optional[str] = Query(None),
    passed: Optional[bool] = Query(None),
    limit: int = Query(500, le=1000),
    offset: int = Query(0),
    db: Session = Depends(get_db),
):
    q = db.query(
        Evaluation.id, Evaluation.session_id, Evaluation.question_id,
        Evaluation.question_title, Evaluation.question_text, Evaluation.question_type,
        Evaluation.answer, Evaluation.score, Evaluation.passed, Evaluation.evaluation_data,
        QASession.agent_name, QASession.conversation_date, QASession.survey_id,
        QASession.survey_title, QASession.conversation_file,
    ).join(QASession, Evaluation.session_id == QASession.id)
    if agent_name:
        q = q.filter(QASession.agent_name == agent_name)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    if question_id:
        q = q.filter(Evaluation.question_id == question_id)
    if passed is not None:
        q = q.filter(Evaluation.passed == passed)
    results = q.order_by(QASession.conversation_date.desc()).offset(offset).limit(limit).all()
    return [
        {
            "id": r[0], "session_id": r[1], "question_id": r[2], "question_title": r[3],
            "question_text": r[4], "question_type": r[5], "answer": r[6],
            "score": r[7] if r[7] is not None else 0.0,
            "passed": r[8] if r[8] is not None else False,
            "evaluation_data": r[9], "agent_name": r[10], "conversation_date": r[11],
            "survey_id": r[12], "survey_title": r[13], "conversation_file": r[14],
        }
        for r in results
    ]


@router_ext.get("/evaluations/stats")
async def get_evaluation_stats(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(QASession)
    if agent_name:
        q = q.filter(QASession.agent_name == agent_name)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    sessions = q.all()
    if not sessions:
        return {"total_sessions": 0, "total_questions": 0, "total_passed": 0, "pass_rate": 0.0, "average_score": 0.0}
    total_q = sum(s.total_questions or 0 for s in sessions)
    total_p = sum(s.questions_passed or 0 for s in sessions)
    avg = sum(s.average_score or 0.0 for s in sessions) / len(sessions)
    return {
        "total_sessions": len(sessions), "total_questions": total_q, "total_passed": total_p,
        "pass_rate": round((total_p / total_q * 100) if total_q else 0, 2),
        "average_score": round(avg, 3),
    }
