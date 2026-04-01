"""
Feedback API routes — submit and retrieve evaluation feedback/corrections.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from central_db.models import get_db, EvaluationFeedback, Evaluation, QASession
from utils.auth import get_current_user

router = APIRouter()


class FeedbackCreate(BaseModel):
    evaluation_id: int
    is_correct: bool
    corrected_answer: Optional[str] = None
    corrected_evidence: Optional[str] = None
    corrected_explanation: Optional[str] = None
    feedback_notes: Optional[str] = None
    severity: Optional[str] = None
    reviewer_name: Optional[str] = None


class FeedbackUpdate(BaseModel):
    is_correct: Optional[bool] = None
    corrected_answer: Optional[str] = None
    corrected_evidence: Optional[str] = None
    corrected_explanation: Optional[str] = None
    feedback_notes: Optional[str] = None
    severity: Optional[str] = None


@router.post("/")
async def create_feedback(
    feedback: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    evaluation = db.query(Evaluation).filter(Evaluation.id == feedback.evaluation_id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    existing = db.query(EvaluationFeedback).filter(
        EvaluationFeedback.evaluation_id == feedback.evaluation_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Feedback already exists. Use PUT to update.")
    data = feedback.dict()
    data["reviewer_name"] = current_user["username"]
    db_feedback = EvaluationFeedback(**data)
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback


@router.get("/{evaluation_id}")
async def get_feedback(evaluation_id: int, db: Session = Depends(get_db)):
    return db.query(EvaluationFeedback).filter(
        EvaluationFeedback.evaluation_id == evaluation_id
    ).first()


@router.put("/{feedback_id}")
async def update_feedback(
    feedback_id: int,
    feedback_update: FeedbackUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    feedback = db.query(EvaluationFeedback).filter(EvaluationFeedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    if feedback.reviewer_name and feedback.reviewer_name != current_user["username"]:
        raise HTTPException(status_code=403, detail="Only the original reviewer can modify this feedback.")
    for field, value in feedback_update.dict(exclude_unset=True).items():
        setattr(feedback, field, value)
    db.commit()
    db.refresh(feedback)
    return feedback


@router.delete("/{feedback_id}")
async def delete_feedback(
    feedback_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    feedback = db.query(EvaluationFeedback).filter(EvaluationFeedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    if feedback.reviewer_name and feedback.reviewer_name != current_user["username"]:
        raise HTTPException(status_code=403, detail="Only the original reviewer can delete this feedback.")
    db.delete(feedback)
    db.commit()
    return {"message": "Feedback deleted successfully"}


@router.get("/stats/summary")
async def get_feedback_stats(db: Session = Depends(get_db)):
    total = db.query(EvaluationFeedback).count()
    correct = db.query(EvaluationFeedback).filter(EvaluationFeedback.is_correct.is_(True)).count()
    incorrect = db.query(EvaluationFeedback).filter(EvaluationFeedback.is_correct.is_(False)).count()
    return {
        "total_feedback": total,
        "correct_evaluations": correct,
        "incorrect_evaluations": incorrect,
        "accuracy_rate": round((correct / total * 100) if total else 0, 2),
    }
