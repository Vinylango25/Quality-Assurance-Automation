"""
QA Results routes — sessions, evaluations, agents, surveys.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

from central_db.models import get_db, QASession, Evaluation

router = APIRouter()


# ─── Pydantic schemas ───────────────────────────────────────────────────────

class EvaluationOut(BaseModel):
    id: int
    question_id: str
    question_title: Optional[str]
    question_text: Optional[str]
    question_type: Optional[str]
    category: Optional[str]
    answer: Optional[str]
    score: Optional[float]
    passed: Optional[bool]
    evidence: Optional[str]
    reasoning: Optional[str]

    class Config:
        from_attributes = True


class SessionOut(BaseModel):
    id: int
    conversation_file: Optional[str]
    agent_name: str
    survey_id: int
    survey_title: Optional[str]
    campaign: Optional[str]
    conversation_date: datetime
    evaluated_at: Optional[datetime]
    duration_seconds: Optional[float]
    total_questions: Optional[int]
    questions_passed: Optional[int]
    average_score: Optional[float]

    class Config:
        from_attributes = True


# ─── Helpers ────────────────────────────────────────────────────────────────

def apply_filters(query, model, start_date, end_date, agent_name, survey_id, campaign):
    if start_date:
        query = query.filter(model.conversation_date >= start_date)
    if end_date:
        query = query.filter(model.conversation_date <= end_date)
    if agent_name:
        query = query.filter(model.agent_name == agent_name)
    if survey_id:
        query = query.filter(model.survey_id == survey_id)
    if campaign:
        query = query.filter(model.campaign == campaign)
    return query


# ─── Routes ─────────────────────────────────────────────────────────────────

@router.get("/sessions", response_model=List[SessionOut])
def list_sessions(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    campaign: Optional[str] = Query(None),
    limit: int = Query(50),
    offset: int = Query(0),
):
    q = db.query(QASession)
    q = apply_filters(q, QASession, start_date, end_date, agent_name, survey_id, campaign)
    return q.order_by(QASession.conversation_date.desc()).offset(offset).limit(limit).all()


@router.get("/sessions/{session_id}", response_model=SessionOut)
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/sessions/{session_id}/evaluations", response_model=List[EvaluationOut])
def get_session_evaluations(session_id: int, db: Session = Depends(get_db)):
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session.evaluations


@router.get("/agents")
def list_agents(db: Session = Depends(get_db)):
    rows = db.query(QASession.agent_name).distinct().all()
    return [r.agent_name for r in rows]


@router.get("/surveys")
def list_surveys(db: Session = Depends(get_db)):
    rows = db.query(QASession.survey_id, QASession.survey_title).distinct().all()
    return [{"survey_id": r.survey_id, "survey_title": r.survey_title} for r in rows]
