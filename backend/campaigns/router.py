"""
Campaigns API router — averages, rankings, trends, distribution.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime

from central_db.models import get_db, QASession

router = APIRouter()

CAMPAIGNS = {
    "ALPHA": {"survey_id": 1001, "title": "Inbound Support Quality Scorecard"},
    "BETA":  {"survey_id": 1002, "title": "Claims Processing Quality Scorecard"},
    "GAMMA": {"survey_id": 1003, "title": "Retention & Renewals Quality Scorecard"},
}


def _base_query(db, start_date, end_date):
    q = db.query(
        QASession.campaign,
        func.count(QASession.id).label("total_sessions"),
        func.avg(QASession.average_score).label("avg_score"),
        func.sum(QASession.questions_passed).label("total_passed"),
        func.sum(QASession.total_questions).label("total_questions"),
    )
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    return q.group_by(QASession.campaign)


@router.get("/averages")
def get_campaign_averages(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    rows = _base_query(db, start_date, end_date).all()
    return [
        {
            "campaign": r.campaign,
            "survey_title": CAMPAIGNS.get(r.campaign, {}).get("title", r.campaign),
            "total_sessions": r.total_sessions,
            "average_score": round(float(r.avg_score or 0), 3),
            "pass_rate": round((r.total_passed / r.total_questions * 100) if r.total_questions else 0, 2),
        }
        for r in rows
    ]


@router.get("/list")
def get_campaigns_list(db: Session = Depends(get_db)):
    rows = db.query(QASession.campaign).distinct().all()
    return [r.campaign for r in rows if r.campaign]


@router.get("/summary")
def get_campaigns_summary(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    return get_campaign_averages(db=db, start_date=start_date, end_date=end_date)


@router.get("/rankings")
def get_campaign_rankings(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    rows = _base_query(db, start_date, end_date).order_by(func.avg(QASession.average_score).desc()).all()
    return [
        {
            "rank": i + 1,
            "campaign": r.campaign,
            "average_score": round(float(r.avg_score or 0), 3),
            "total_sessions": r.total_sessions,
            "pass_rate": round((r.total_passed / r.total_questions * 100) if r.total_questions else 0, 2),
        }
        for i, r in enumerate(rows)
    ]


@router.get("/trends")
def get_campaign_trends(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    q = db.query(
        QASession.campaign,
        func.date(QASession.conversation_date).label("date"),
        func.avg(QASession.average_score).label("avg_score"),
        func.count(QASession.id).label("count"),
    )
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    rows = q.group_by(QASession.campaign, func.date(QASession.conversation_date)).order_by(func.date(QASession.conversation_date)).all()
    trends: dict = {}
    for r in rows:
        trends.setdefault(r.campaign, []).append({
            "date": str(r.date),
            "avg_score": round(float(r.avg_score or 0), 3),
            "sessions": r.count,
        })
    return trends


@router.get("/distribution")
def get_campaign_distribution(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    rows = _base_query(db, start_date, end_date).all()
    total = sum(r.total_sessions for r in rows) or 1
    return [
        {
            "campaign": r.campaign,
            "total_sessions": r.total_sessions,
            "percentage": round(r.total_sessions / total * 100, 2),
        }
        for r in rows
    ]
