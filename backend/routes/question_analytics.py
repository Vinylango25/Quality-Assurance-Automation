"""
Question analytics routes — difficulty ranking and trend analysis per question.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime
import numpy as np

from central_db.models import get_db, QASession, Evaluation

router = APIRouter()


@router.get("/question-difficulty-ranking")
async def get_question_difficulty_ranking(
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(
        Evaluation.question_id,
        Evaluation.question_title,
        Evaluation.question_type,
        func.avg(Evaluation.score).label("avg_score"),
        func.count(Evaluation.id).label("total_evaluations"),
        func.sum(func.cast(Evaluation.passed, func.Integer if hasattr(func, "Integer") else Evaluation.passed)).label("times_passed"),
    ).join(QASession, Evaluation.session_id == QASession.id)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    results = q.group_by(Evaluation.question_id, Evaluation.question_title, Evaluation.question_type).order_by(func.avg(Evaluation.score).asc()).all()
    ranking = []
    for i, r in enumerate(results, 1):
        pass_rate = (r.times_passed / r.total_evaluations * 100) if r.total_evaluations else 0
        difficulty = "Easy" if pass_rate >= 80 else "Moderate" if pass_rate >= 60 else "Hard" if pass_rate >= 40 else "Very Hard"
        ranking.append({
            "rank": i,
            "question_id": r.question_id,
            "question_title": r.question_title,
            "question_type": r.question_type,
            "avg_score": round(float(r.avg_score or 0), 3),
            "pass_rate": round(pass_rate, 2),
            "difficulty": difficulty,
            "total_evaluations": r.total_evaluations,
        })
    return ranking


@router.get("/question-trends")
async def get_question_trends(
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    q = db.query(
        Evaluation.question_id,
        Evaluation.question_title,
        func.date(QASession.conversation_date).label("date"),
        func.avg(Evaluation.score).label("avg_score"),
        func.count(Evaluation.id).label("eval_count"),
    ).join(QASession, Evaluation.session_id == QASession.id)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    results = q.group_by(Evaluation.question_id, Evaluation.question_title, func.date(QASession.conversation_date)).all()
    questions_data: dict = {}
    for r in results:
        qid = r.question_id
        if qid not in questions_data:
            questions_data[qid] = {"question_id": qid, "question_title": r.question_title, "timeline": []}
        questions_data[qid]["timeline"].append({"date": str(r.date), "avg_score": round(float(r.avg_score or 0), 3), "eval_count": r.eval_count})
    metrics = []
    for qid, qdata in questions_data.items():
        tl = sorted(qdata["timeline"], key=lambda x: x["date"])
        if len(tl) < 2:
            continue
        scores = [t["avg_score"] for t in tl]
        variance = float(np.var(scores))
        mid = len(scores) // 2
        trend_change = float(np.mean(scores[mid:]) - np.mean(scores[:mid]))
        metrics.append({
            **qdata,
            "timeline": tl,
            "overall_avg_score": round(float(np.mean(scores)), 3),
            "variance": round(variance, 4),
            "trend_change": round(trend_change, 3),
            "trend_direction": "improving" if trend_change > 0.05 else "declining" if trend_change < -0.05 else "stable",
        })
    metrics.sort(key=lambda x: x["variance"], reverse=True)
    return metrics[:limit]
