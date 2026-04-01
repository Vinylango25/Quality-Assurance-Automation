"""
Transcript API route — returns full conversation transcript for a session.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from central_db.models import get_db, QASession

router_transcript = APIRouter()


@router_transcript.get("/sessions/{session_id}/transcript")
async def get_session_transcript(session_id: int, db: Session = Depends(get_db)):
    session = db.query(QASession).filter(QASession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if not session.conversation_transcript:
        raise HTTPException(status_code=404, detail="No transcript stored for this session")
    if not isinstance(session.conversation_transcript, list):
        raise HTTPException(status_code=500, detail="Invalid transcript format")
    return {
        "session_id": session.id,
        "agent_name": session.agent_name,
        "conversation_date": session.conversation_date,
        "duration_seconds": session.duration_seconds,
        "total_segments": session.total_segments,
        "segments": session.conversation_transcript,
    }
