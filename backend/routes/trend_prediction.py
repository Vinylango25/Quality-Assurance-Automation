"""
Trend prediction routes — linear regression on historical scores.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
import numpy as np

from central_db.models import get_db, QASession

router = APIRouter()


def _predict(dates, scores, days_ahead=7):
    if len(dates) < 3:
        return None
    first = min(dates)
    X = np.array([(d - first).days for d in dates], dtype=float).reshape(-1, 1)
    y = np.array(scores, dtype=float)
    # simple linear regression
    X_mean, y_mean = X.mean(), y.mean()
    slope = float(np.sum((X.flatten() - X_mean) * (y - y_mean)) / np.sum((X.flatten() - X_mean) ** 2))
    intercept = y_mean - slope * X_mean
    fitted = (X.flatten() * slope + intercept).tolist()
    last_day = int(X[-1][0])
    future_X = np.array([last_day + i for i in range(1, days_ahead + 1)], dtype=float)
    future_scores = np.clip(future_X * slope + intercept, 0, 1).tolist()
    future_dates = [first + timedelta(days=int(last_day + i)) for i in range(1, days_ahead + 1)]
    residuals = y - np.array(fitted)
    std_err = float(np.std(residuals))
    trend = "improving" if slope > 0.005 else "declining" if slope < -0.005 else "stable"
    ss_res = float(np.sum(residuals ** 2))
    ss_tot = float(np.sum((y - y_mean) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot != 0 else 0
    return {
        "historical": {"dates": [d.strftime("%Y-%m-%d") for d in dates], "scores": scores, "fitted": fitted},
        "predictions": {
            "dates": [d.strftime("%Y-%m-%d") for d in future_dates],
            "scores": future_scores,
            "upper_bound": np.clip(np.array(future_scores) + 1.96 * std_err, 0, 1).tolist(),
            "lower_bound": np.clip(np.array(future_scores) - 1.96 * std_err, 0, 1).tolist(),
        },
        "trend": trend,
        "slope": round(slope, 6),
        "confidence": 95,
        "r_squared": round(r2, 4),
    }


@router.get("/trend-prediction")
async def get_trend_prediction(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    days_ahead: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
):
    q = db.query(
        func.date(QASession.conversation_date).label("date"),
        func.avg(QASession.average_score).label("avg_score"),
    )
    if agent_name:
        q = q.filter(QASession.agent_name == agent_name)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    results = q.group_by(func.date(QASession.conversation_date)).order_by(func.date(QASession.conversation_date)).all()
    if len(results) < 3:
        return {"error": "Insufficient data", "data_points": len(results)}
    dates = [datetime.strptime(str(r.date), "%Y-%m-%d") for r in results]
    scores = [float(r.avg_score) for r in results]
    prediction = _predict(dates, scores, days_ahead)
    return prediction or {"error": "Unable to generate prediction"}
