"""
Anomaly detection routes — z-score based outlier detection on session scores.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import numpy as np

from central_db.models import get_db, QASession

router = APIRouter()


def _detect(scores, threshold=2.0):
    arr = np.array([0.0 if s is None else s for s in scores], dtype=float)
    if len(arr) < 3:
        return np.zeros(len(arr), dtype=bool)
    mean, std = arr.mean(), arr.std()
    if std == 0:
        return np.zeros(len(arr), dtype=bool)
    return np.abs((arr - mean) / std) > threshold


@router.get("/anomalies")
async def get_anomalies(
    agent_name: Optional[str] = Query(None),
    survey_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    threshold: float = Query(2.0, ge=1.0, le=4.0),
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
    if len(sessions) < 3:
        return {"anomalies": [], "statistics": {"total_sessions": len(sessions), "error": "Insufficient data"}}
    scores = [s.average_score if s.average_score is not None else 0.0 for s in sessions]
    mean_s, std_s = float(np.mean(scores)), float(np.std(scores))
    is_anomaly = _detect(scores, threshold)
    anomalies = []
    for i, session in enumerate(sessions):
        if is_anomaly[i]:
            sc = scores[i]
            z = abs((sc - mean_s) / std_s) if std_s > 0 else 0.0
            anomalies.append({
                "session_id": session.id,
                "agent_name": session.agent_name,
                "conversation_date": session.conversation_date.isoformat(),
                "score": round(sc, 3),
                "z_score": round(z, 2),
                "type": "positive" if sc > mean_s else "negative",
                "severity": "high" if z > 3 else "medium" if z > 2.5 else "low",
                "deviation_from_mean": round(sc - mean_s, 3),
            })
    anomalies.sort(key=lambda x: x["z_score"], reverse=True)
    return {
        "anomalies": anomalies,
        "statistics": {
            "total_sessions": len(sessions),
            "anomaly_count": len(anomalies),
            "anomaly_rate": round(len(anomalies) / len(sessions) * 100, 2),
            "mean_score": round(mean_s, 3),
            "std_score": round(std_s, 3),
            "threshold": threshold,
        },
    }
