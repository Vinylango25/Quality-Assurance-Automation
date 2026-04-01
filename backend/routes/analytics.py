"""
Analytics API routes — summary, trends, agent performance, heatmap, word cloud.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime

from central_db.models import get_db, QASession, Evaluation, AgentMetadata, IssueCloud
from issue_cloud import build_issue_cloud_it

router = APIRouter()


def _filters(q, start_date, end_date, agent_name, survey_id, campaign=None):
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    if agent_name:
        q = q.filter(QASession.agent_name == agent_name)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if campaign:
        q = q.filter(QASession.campaign == campaign)
    return q


@router.get("/summary")
def analytics_summary(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    campaign: Optional[str] = Query(None),
):
    q = _filters(db.query(QASession), start_date, end_date, agent_name, survey_id, campaign)
    total_sessions = q.count()
    avg_score = db.query(func.avg(QASession.average_score))
    avg_score = _filters(avg_score, start_date, end_date, agent_name, survey_id, campaign).scalar()
    passed_sessions = _filters(
        db.query(func.count(QASession.id)).filter(QASession.average_score >= 0.75),
        start_date, end_date, agent_name, survey_id, campaign
    ).scalar() or 0
    pass_rate = (passed_sessions / total_sessions * 100) if total_sessions > 0 else 0
    total_q = _filters(
        db.query(Evaluation.question_id).join(QASession, Evaluation.session_id == QASession.id),
        start_date, end_date, agent_name, survey_id, campaign
    ).count()
    return {
        "total_sessions": total_sessions,
        "average_score": round(avg_score, 3) if avg_score else None,
        "pass_rate": round(pass_rate, 2),
        "total_questions_evaluated": total_q,
    }


@router.get("/scores/trend")
def score_trend(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    campaign: Optional[str] = Query(None),
):
    q = db.query(
        func.date(QASession.conversation_date).label("date"),
        func.avg(QASession.average_score).label("avg_score"),
        func.count(QASession.id).label("count"),
        func.sum(QASession.questions_passed).label("total_passed"),
        func.sum(QASession.total_questions).label("total_questions"),
    )
    q = _filters(q, start_date, end_date, agent_name, survey_id, campaign)
    rows = q.group_by(func.date(QASession.conversation_date)).order_by(func.date(QASession.conversation_date)).all()
    return [
        {
            "date": str(r.date),
            "average_score": round(r.avg_score, 3) if r.avg_score else 0,
            "sessions": r.count,
            "pass_rate": round((r.total_passed / r.total_questions * 100) if r.total_questions else 0, 2),
        }
        for r in rows
    ]


@router.get("/agents")
def agent_performance(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    campaign: Optional[str] = Query(None),
):
    q = db.query(
        QASession.agent_name,
        func.count(QASession.id).label("total_sessions"),
        func.avg(QASession.average_score).label("avg_score"),
        func.sum(QASession.questions_passed).label("total_passed"),
        func.sum(QASession.total_questions).label("total_questions"),
    )
    q = _filters(q, start_date, end_date, agent_name, survey_id, campaign)
    rows = q.group_by(QASession.agent_name).order_by(func.avg(QASession.average_score).desc()).all()
    return [
        {
            "agent_name": r.agent_name,
            "total_sessions": r.total_sessions,
            "average_score": round(r.avg_score, 3) if r.avg_score else 0,
            "pass_rate": round((r.total_passed / r.total_questions * 100) if r.total_questions else 0, 2),
        }
        for r in rows
    ]


@router.get("/questions")
def question_analysis(
    db: Session = Depends(get_db),
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    campaign: Optional[str] = Query(None),
):
    q = db.query(
        Evaluation.question_id,
        Evaluation.question_title,
        Evaluation.question_type,
        func.avg(Evaluation.score).label("avg_score"),
        func.count(Evaluation.id).label("total_evaluations"),
        func.sum(func.cast(Evaluation.passed, func.Integer if hasattr(func, 'Integer') else Evaluation.passed)).label("times_passed"),
    ).join(QASession, Evaluation.session_id == QASession.id)
    q = _filters(q, start_date, end_date, agent_name, survey_id, campaign)
    results = q.group_by(Evaluation.question_id, Evaluation.question_title, Evaluation.question_type).all()
    return [
        {
            "question_id": r.question_id,
            "question_title": r.question_title,
            "question_type": r.question_type,
            "avg_score": round(float(r.avg_score or 0), 3),
            "total_evaluations": r.total_evaluations,
            "pass_rate": round((r.times_passed / r.total_evaluations * 100) if r.total_evaluations else 0, 2),
        }
        for r in results
    ]


@router.get("/teams")
def team_comparison(
    db: Session = Depends(get_db),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    teams_data = db.query(AgentMetadata.team, AgentMetadata.agent_name).filter(
        AgentMetadata.team.isnot(None), AgentMetadata.team != ""
    ).all()
    teams_dict: dict = {}
    for row in teams_data:
        teams_dict.setdefault(row.team, []).append(row.agent_name)

    team_stats = []
    for team_name, agents in teams_dict.items():
        q = db.query(
            func.avg(QASession.average_score).label("avg_score"),
            func.count(QASession.id).label("total_sessions"),
            func.sum(QASession.questions_passed).label("total_passed"),
            func.sum(QASession.total_questions).label("total_questions"),
        ).filter(QASession.agent_name.in_(agents), QASession.campaign == team_name)
        if survey_id:
            q = q.filter(QASession.survey_id == survey_id)
        if start_date:
            q = q.filter(QASession.conversation_date >= start_date)
        if end_date:
            q = q.filter(QASession.conversation_date <= end_date)
        result = q.first()
        avg_score = float(result.avg_score or 0) if result else 0
        total_sessions = result.total_sessions or 0 if result else 0
        total_passed = result.total_passed or 0 if result else 0
        total_questions = result.total_questions or 0 if result else 0
        team_stats.append({
            "team": team_name,
            "avg_score": round(avg_score, 3),
            "total_sessions": total_sessions,
            "pass_rate": round((total_passed / total_questions * 100) if total_questions else 0, 2),
            "member_count": len(agents),
        })
    team_stats.sort(key=lambda x: x["avg_score"], reverse=True)
    for i, t in enumerate(team_stats):
        t["percentile"] = round(((len(team_stats) - i) / len(team_stats)) * 100, 1)
    return team_stats


@router.get("/word-cloud")
def word_cloud(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    campaign: Optional[str] = Query(None),
    limit: int = Query(50),
    db: Session = Depends(get_db),
):
    q = db.query(IssueCloud)
    if agent_name:
        q = q.filter(IssueCloud.agent_name == agent_name)
    if survey_id:
        q = q.filter(IssueCloud.survey_id == survey_id)
    if campaign:
        q = q.filter(IssueCloud.campaign == campaign)
    rows = q.order_by(IssueCloud.value.desc()).limit(limit).all()
    return [{"text": r.phrase, "value": r.value} for r in rows]


@router.get("/heatmap")
def heatmap(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    campaign: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(
        QASession.agent_name,
        func.date(QASession.conversation_date).label("date"),
        func.avg(QASession.average_score).label("avg_score"),
    )
    q = _filters(q, start_date, end_date, agent_name, survey_id, campaign)
    results = q.group_by(QASession.agent_name, func.date(QASession.conversation_date)).all()
    agents = sorted(set(r.agent_name for r in results))
    dates = sorted(set(str(r.date) for r in results))
    if not dates:
        return {"data": [], "xAxisLabels": [], "yAxisLabels": []}
    val_map = {(r.agent_name, str(r.date)): float(r.avg_score) for r in results if r.avg_score is not None}
    matrix = [[val_map.get((a, d)) for d in dates] for a in agents]
    return {"data": matrix, "xAxisLabels": dates, "yAxisLabels": agents}
