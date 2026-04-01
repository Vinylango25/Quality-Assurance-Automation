"""
Agent forecast routes — exponential moving average based performance forecasting.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
import numpy as np

from central_db.models import get_db, QASession

router = APIRouter()


def _ema(data, alpha=0.3):
    data = np.array(data, dtype=float)
    ema = np.zeros(len(data))
    ema[0] = data[0]
    for i in range(1, len(data)):
        ema[i] = alpha * data[i] + (1 - alpha) * ema[i - 1]
    return ema


def _forecast(dates, scores, days_ahead=7, alpha=0.3):
    scores = [s for s in scores if s is not None]
    if len(scores) < 3:
        return None
    ema = _ema(scores, alpha)
    momentum = float(np.mean(scores[-3:]) - np.mean(scores[-6:-3])) if len(scores) >= 6 else 0.0
    last_ema = float(ema[-1])
    forecast_vals = [float(np.clip(last_ema + momentum * (0.95 ** i) * (i + 1) / days_ahead, 0, 1)) for i in range(days_ahead)]
    last_date = max(dates)
    forecast_dates = [last_date + timedelta(days=i + 1) for i in range(days_ahead)]
    variance = float(np.var(scores))
    avg = float(np.mean(scores))
    risk_score = min(100, (variance * 100) + max(0, (0.7 - avg) * 100))
    risk_level = "high" if risk_score > 60 else "medium" if risk_score > 30 else "low"
    return {
        "historical": {"dates": [d.strftime("%Y-%m-%d") for d in dates], "scores": scores, "ema": ema.tolist()},
        "forecast": {"dates": [d.strftime("%Y-%m-%d") for d in forecast_dates], "scores": forecast_vals},
        "momentum": {"value": round(momentum, 4), "direction": "accelerating" if momentum > 0.03 else "decelerating" if momentum < -0.03 else "stable"},
        "risk": {"score": round(risk_score, 2), "level": risk_level},
        "current_score": round(float(scores[-1]), 3),
        "forecast_avg": round(float(np.mean(forecast_vals)), 3),
    }


@router.get("/agent-forecast")
async def get_agent_forecast(
    agent_name: str = Query(...),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    days_ahead: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
):
    q = db.query(func.date(QASession.conversation_date).label("date"), func.avg(QASession.average_score).label("avg_score")).filter(QASession.agent_name == agent_name)
    if survey_id:
        q = q.filter(QASession.survey_id == survey_id)
    if start_date:
        q = q.filter(QASession.conversation_date >= start_date)
    if end_date:
        q = q.filter(QASession.conversation_date <= end_date)
    results = q.group_by(func.date(QASession.conversation_date)).order_by(func.date(QASession.conversation_date)).all()
    valid = [r for r in results if r.avg_score is not None]
    if len(valid) < 3:
        return {"error": "Insufficient data", "agent_name": agent_name}
    dates = [datetime.strptime(str(r.date), "%Y-%m-%d") for r in valid]
    scores = [float(r.avg_score) for r in valid]
    result = _forecast(dates, scores, days_ahead)
    if result:
        result["agent_name"] = agent_name
    return result or {"error": "Unable to generate forecast", "agent_name": agent_name}


@router.get("/agent-forecast/at-risk")
async def get_at_risk_agents(
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    risk_threshold: str = Query("medium"),
    limit: int = Query(20),
    db: Session = Depends(get_db),
):
    agents_q = db.query(QASession.agent_name, func.count(QASession.id).label("count"))
    if survey_id:
        agents_q = agents_q.filter(QASession.survey_id == survey_id)
    if start_date:
        agents_q = agents_q.filter(QASession.conversation_date >= start_date)
    if end_date:
        agents_q = agents_q.filter(QASession.conversation_date <= end_date)
    agents = agents_q.group_by(QASession.agent_name).having(func.count(QASession.id) >= 3).all()
    risk_map = {"low": 0, "medium": 1, "high": 2}
    threshold_val = risk_map.get(risk_threshold, 1)
    at_risk = []
    for agent in agents:
        q = db.query(func.date(QASession.conversation_date).label("date"), func.avg(QASession.average_score).label("avg_score")).filter(QASession.agent_name == agent.agent_name)
        if survey_id:
            q = q.filter(QASession.survey_id == survey_id)
        results = q.group_by(func.date(QASession.conversation_date)).order_by(func.date(QASession.conversation_date)).all()
        valid = [r for r in results if r.avg_score is not None]
        if len(valid) >= 3:
            dates = [datetime.strptime(str(r.date), "%Y-%m-%d") for r in valid]
            scores = [float(r.avg_score) for r in valid]
            fc = _forecast(dates, scores)
            if fc and risk_map.get(fc["risk"]["level"], 0) >= threshold_val:
                at_risk.append({"agent_name": agent.agent_name, "current_score": fc["current_score"], "forecast_avg": fc["forecast_avg"], "risk_score": fc["risk"]["score"], "risk_level": fc["risk"]["level"], "momentum": fc["momentum"]["value"]})
    at_risk.sort(key=lambda x: x["risk_score"], reverse=True)
    return at_risk[:limit]
