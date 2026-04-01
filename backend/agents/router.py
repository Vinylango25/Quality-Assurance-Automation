"""
Agents API router — summary, list, detail, top performers, needs attention.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime

from central_db.models import get_db, QASession, AgentMetadata, AgentDailyInsights

router = APIRouter()


def _date_filters(q, start_date, end_date, campaign, survey_id):
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    if campaign and campaign != "All":
        q = q.filter(QASession.campaign == campaign)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    return q


@router.get("/summary")
def get_agent_summary(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    campaign: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
):
    q = db.query(
        func.count(func.distinct(QASession.agent_name)).label("total_agents"),
        func.avg(QASession.average_score).label("avg_score"),
        func.count(QASession.id).label("total_sessions"),
        func.sum(QASession.total_questions).label("total_questions"),
        func.sum(QASession.questions_passed).label("total_passed"),
    )
    q = _date_filters(q, start_date, end_date, campaign, survey_id)
    result = q.first()
    total_q = result.total_questions or 0
    total_p = result.total_passed or 0
    return {
        "total_agents": result.total_agents or 0,
        "avgQAScore": round(float(result.avg_score or 0), 3),
        "tickets_evaluated": result.total_sessions or 0,
        "total_agent_failed_tickets": (total_q - total_p),
        "total_agent_tickets": total_q,
    }


@router.get("/list")
def get_agents_list(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    campaign: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    page: int = Query(0),
    page_size: int = Query(20),
):
    q = db.query(
        QASession.agent_name,
        func.count(QASession.id).label("total_sessions"),
        func.avg(QASession.average_score).label("avg_score"),
        func.sum(QASession.questions_passed).label("total_passed"),
        func.sum(QASession.total_questions).label("total_questions"),
        QASession.campaign,
    )
    q = _date_filters(q, start_date, end_date, campaign, survey_id)
    total = q.group_by(QASession.agent_name, QASession.campaign).count()
    rows = q.group_by(QASession.agent_name, QASession.campaign).order_by(
        func.avg(QASession.average_score).desc()
    ).offset(page * page_size).limit(page_size).all()
    agents = [
        {
            "name": r.agent_name,
            "total_sessions": r.total_sessions,
            "average_score": round(float(r.avg_score or 0), 3),
            "pass_rate": round((r.total_passed / r.total_questions * 100) if r.total_questions else 0, 2),
            "campaign": [r.campaign] if r.campaign else [],
        }
        for r in rows
    ]
    return {"agents": agents, "total": total}


@router.get("/top-performers")
def get_top_performers(
    db: Session = Depends(get_db),
    limit: int = Query(5),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    campaign: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
):
    q = db.query(
        QASession.agent_name,
        func.avg(QASession.average_score).label("avg_score"),
        func.count(QASession.id).label("total_sessions"),
        QASession.campaign,
    )
    q = _date_filters(q, start_date, end_date, campaign, survey_id)
    rows = q.group_by(QASession.agent_name, QASession.campaign).order_by(
        func.avg(QASession.average_score).desc()
    ).limit(limit).all()
    return [
        {"name": r.agent_name, "average_score": round(float(r.avg_score or 0), 3),
         "total_sessions": r.total_sessions, "campaign": r.campaign}
        for r in rows
    ]


@router.get("/needs-attention")
def get_needs_attention(
    db: Session = Depends(get_db),
    limit: int = Query(5),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    campaign: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
):
    q = db.query(
        QASession.agent_name,
        func.avg(QASession.average_score).label("avg_score"),
        func.count(QASession.id).label("total_sessions"),
        QASession.campaign,
    )
    q = _date_filters(q, start_date, end_date, campaign, survey_id)
    rows = q.group_by(QASession.agent_name, QASession.campaign).order_by(
        func.avg(QASession.average_score).asc()
    ).limit(limit).all()
    return [
        {"name": r.agent_name, "average_score": round(float(r.avg_score or 0), 3),
         "total_sessions": r.total_sessions, "campaign": r.campaign}
        for r in rows
    ]


@router.get("/detail/{agent_name}")
def get_agent_detail(
    agent_name: str,
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    q = db.query(QASession).filter(QASession.agent_name == agent_name)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    sessions = q.order_by(QASession.conversation_date.desc()).all()
    if not sessions:
        return {"agent_name": agent_name, "sessions": [], "total_sessions": 0}
    avg = sum(s.average_score or 0 for s in sessions) / len(sessions)
    return {
        "agent_name": agent_name,
        "total_sessions": len(sessions),
        "average_score": round(avg, 3),
        "sessions": [
            {
                "id": s.id, "conversation_file": s.conversation_file,
                "conversation_date": str(s.conversation_date),
                "average_score": s.average_score, "campaign": s.campaign,
                "questions_passed": s.questions_passed, "total_questions": s.total_questions,
            }
            for s in sessions[:50]
        ],
    }
