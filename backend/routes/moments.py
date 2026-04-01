"""
Moments API routes — sentiment, emotion, moment events, and dead air per session.
"""

import os
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any, List

from central_db.models import get_db, QASession, Moment, MomentEvent, DeadAirEvent

router = APIRouter()


def _fetch_moments(db: Session, conversation_file: str) -> List[dict]:
    moments = db.query(Moment).filter(
        Moment.conversation_file == conversation_file
    ).order_by(Moment.start_time.asc()).all()
    return [
        {
            "id": m.id, "speaker": m.speaker, "start_time": m.start_time,
            "end_time": m.end_time, "sentiment": m.sentiment,
            "sentiment_score": m.sentiment_score, "emotion": m.emotion,
            "emotion_score": m.emotion_score, "text": m.text,
            "moment_type": m.moment_type, "confidence": m.confidence,
            "model_name": m.model_name,
        }
        for m in moments
    ]


def _fetch_moment_events(db: Session, conversation_file: str) -> List[dict]:
    events = db.query(MomentEvent).filter(
        MomentEvent.conversation_file == conversation_file
    ).order_by(MomentEvent.start_time.asc()).all()
    return [
        {
            "id": e.id, "moment_type": e.moment_type, "speaker": e.speaker,
            "start_time": e.start_time, "end_time": e.end_time, "text": e.text,
            "confidence": e.confidence, "reasoning": e.reasoning,
            "context_before": e.context_before, "context_after": e.context_after,
        }
        for e in events
    ]


def _fetch_dead_air(db: Session, conversation_file: str) -> List[dict]:
    if not conversation_file:
        return []
    filename = os.path.basename(conversation_file)
    events = db.query(DeadAirEvent).filter(
        DeadAirEvent.conversation_file == filename
    ).order_by(DeadAirEvent.start_time.asc()).all()
    return [
        {
            "id": da.id, "start_time": da.start_time, "end_time": da.end_time,
            "duration": da.duration, "event_type": da.event_type,
            "previous_speaker": da.previous_speaker, "next_speaker": da.next_speaker,
            "previous_text": da.previous_text, "next_text": da.next_text,
        }
        for da in events
    ]


@router.get("/sessions/{session_id}/moments-viz")
async def get_moments_visualization(session_id: int, db: Session = Depends(get_db)) -> Dict[str, Any]:
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    conv_file = session.conversation_file
    moments = _fetch_moments(db, conv_file)
    moment_events = _fetch_moment_events(db, conv_file)
    dead_air = _fetch_dead_air(db, conv_file)
    return {
        "session_id": session_id,
        "conversation_file": conv_file,
        "moments": moments,
        "moment_events": moment_events,
        "dead_air": dead_air,
        "summary": {
            "total_moments": len(moments),
            "total_moment_events": len(moment_events),
            "total_dead_air_events": len(dead_air),
        },
    }


@router.get("/sessions/{session_id}/moments")
async def get_session_moments(session_id: int, db: Session = Depends(get_db)):
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    moments = _fetch_moments(db, session.conversation_file)
    return {"session_id": session_id, "moments": moments, "total": len(moments)}


@router.get("/sessions/{session_id}/moment-events")
async def get_session_moment_events(session_id: int, db: Session = Depends(get_db)):
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    events = _fetch_moment_events(db, session.conversation_file)
    return {"session_id": session_id, "moment_events": events, "total": len(events)}


@router.get("/sessions/{session_id}/dead-air")
async def get_session_dead_air(session_id: int, db: Session = Depends(get_db)):
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    dead_air = _fetch_dead_air(db, session.conversation_file)
    return {"session_id": session_id, "dead_air": dead_air, "total": len(dead_air)}
