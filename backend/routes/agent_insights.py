"""
Agent Insights API routes — AI-generated daily performance insights per agent.
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime
from pydantic import BaseModel

from central_db.models import get_db, AgentDailyInsights
from realtime.ws_manager import manager

router = APIRouter()


class NoteUpdate(BaseModel):
    note: str


@router.get("/agents")
async def get_agents_with_insights(db: Session = Depends(get_db)):
    results = db.query(
        AgentDailyInsights.agent_name,
        func.count(AgentDailyInsights.id).label("insight_count"),
        func.max(AgentDailyInsights.analysis_date).label("last_updated"),
    ).group_by(AgentDailyInsights.agent_name).order_by(desc("last_updated")).all()
    return [
        {"agent_name": r.agent_name, "insight_count": r.insight_count, "last_updated": r.last_updated}
        for r in results
    ]


@router.get("/agent/{agent_name}/latest")
async def get_latest_agent_insights(agent_name: str, db: Session = Depends(get_db)):
    insight = db.query(AgentDailyInsights).filter(
        AgentDailyInsights.agent_name == agent_name
    ).order_by(AgentDailyInsights.analysis_date.desc()).first()
    if not insight:
        raise HTTPException(status_code=404, detail=f"No insights found for agent {agent_name}")
    return {
        "id": insight.id,
        "agent_name": insight.agent_name,
        "analysis_date": insight.analysis_date,
        "strengths": [insight.strength_1, insight.strength_2],
        "improvements": [insight.improvement_1, insight.improvement_2],
        "user_notes": insight.user_notes,
        "metadata": {
            "sessions_analyzed": insight.sessions_analyzed,
            "period_start": insight.period_start,
            "period_end": insight.period_end,
            "avg_score": round(insight.avg_score, 3) if insight.avg_score else None,
        },
    }


@router.get("/agent/{agent_name}/history")
async def get_agent_insights_history(
    agent_name: str,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(10),
    db: Session = Depends(get_db),
):
    q = db.query(AgentDailyInsights).filter(AgentDailyInsights.agent_name == agent_name)
    if start_date:
        q = q.filter(AgentDailyInsights.analysis_date >= start_date)
    if end_date:
        q = q.filter(AgentDailyInsights.analysis_date <= end_date)
    insights = q.order_by(AgentDailyInsights.analysis_date.desc()).limit(limit).all()
    return [
        {
            "id": i.id,
            "analysis_date": i.analysis_date,
            "strengths": [i.strength_1, i.strength_2],
            "improvements": [i.improvement_1, i.improvement_2],
            "user_notes": i.user_notes,
            "avg_score": round(i.avg_score, 3) if i.avg_score else None,
        }
        for i in insights
    ]


@router.post("/insight/{insight_id}/note")
async def update_insight_note(insight_id: int, note_update: NoteUpdate, db: Session = Depends(get_db)):
    insight = db.query(AgentDailyInsights).filter(AgentDailyInsights.id == insight_id).first()
    if not insight:
        raise HTTPException(status_code=404, detail=f"Insight {insight_id} not found")
    insight.user_notes = note_update.note
    db.commit()
    await manager.broadcast({"type": "agent_insight_updated", "agent_name": insight.agent_name, "insight_id": insight.id})
    return {"status": "success", "message": "Note updated"}
