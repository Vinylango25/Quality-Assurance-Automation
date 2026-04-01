"""
SQLAlchemy ORM models for Quality Assurance Project.
SQLite by default; set DATABASE_URL env var for PostgreSQL.
"""

import os
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, DateTime,
    Text, JSON, Boolean, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./qa_tool.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ─────────────────────────────────────────────
# Core tables
# ─────────────────────────────────────────────

class QASession(Base):
    __tablename__ = "qa_sessions"

    id = Column(Integer, primary_key=True, index=True)
    conversation_file = Column(String, nullable=True)
    conversation_transcript = Column(JSON, nullable=True)
    agent_name = Column(String, index=True, nullable=False)
    survey_id = Column(Integer, index=True, nullable=False)
    survey_title = Column(String)
    conversation_date = Column(DateTime, index=True, nullable=False)
    evaluated_at = Column(DateTime, default=datetime.utcnow, index=True)
    duration_seconds = Column(Float)
    total_segments = Column(Integer)
    agent_utterances = Column(Integer)
    caller_utterances = Column(Integer)
    total_questions = Column(Integer)
    questions_passed = Column(Integer)
    average_score = Column(Float)
    ticket_id = Column(Integer, index=True, nullable=True)
    campaign = Column(String, index=True)

    evaluations = relationship("Evaluation", back_populates="session", cascade="all, delete-orphan")


class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("qa_sessions.id"), nullable=False, index=True)
    question_id = Column(String, index=True, nullable=False)
    question_title = Column(String)
    question_text = Column(Text)
    question_type = Column(String, index=True)
    category = Column(String, index=True)
    evaluation_data = Column(JSON, nullable=False)
    answer = Column(String, index=True)
    score = Column(Float, nullable=True, index=True)
    passed = Column(Boolean, index=True)
    evidence = Column(Text, nullable=True)
    reasoning = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("QASession", back_populates="evaluations")
    feedback = relationship("EvaluationFeedback", back_populates="evaluation", uselist=False, cascade="all, delete-orphan")


class EvaluationFeedback(Base):
    __tablename__ = "evaluation_feedback"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False, index=True)
    is_correct = Column(Boolean, index=True)
    corrected_answer = Column(String)
    corrected_evidence = Column(Text)
    corrected_explanation = Column(Text)
    feedback_notes = Column(Text)
    reviewer_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    evaluation = relationship("Evaluation", back_populates="feedback")


class AgentMetadata(Base):
    __tablename__ = "agent_metadata"

    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String, unique=True, index=True, nullable=False)
    employee_id = Column(String)
    team = Column(String, index=True)
    location = Column(String)
    total_evaluations = Column(Integer, default=0)
    average_score = Column(Float)
    last_evaluated_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class Moment(Base):
    __tablename__ = "moments"

    id = Column(Integer, primary_key=True, index=True)
    conversation_file = Column(String, nullable=False, index=True)
    agent_name = Column(String, index=True, nullable=True)
    campaign = Column(String, index=True, nullable=True)
    survey_id = Column(Integer, index=True, nullable=True)
    moment_type = Column(String, nullable=False, index=True)
    sentiment = Column(String, index=True)
    sentiment_score = Column(Float)
    emotion = Column(String)
    emotion_score = Column(Float)
    start_time = Column(Float, nullable=False, index=True)
    end_time = Column(Float)
    speaker = Column(String, nullable=False, index=True)
    text = Column(Text, nullable=False)
    confidence = Column(Float)
    model_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class MomentEvent(Base):
    __tablename__ = "moment_events"

    id = Column(Integer, primary_key=True, index=True)
    conversation_file = Column(String, nullable=False, index=True)
    moment_type = Column(String, nullable=False, index=True)
    start_time = Column(Float, nullable=False, index=True)
    end_time = Column(Float)
    speaker = Column(String, nullable=False)
    text = Column(Text, nullable=False)
    confidence = Column(Float)
    reasoning = Column(Text)
    context_before = Column(Text)
    context_after = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class DeadAirEvent(Base):
    __tablename__ = "dead_air_events"

    id = Column(Integer, primary_key=True, index=True)
    conversation_file = Column(String, nullable=False, index=True)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    previous_speaker = Column(String)
    next_speaker = Column(String)
    previous_text = Column(Text)
    next_text = Column(Text)
    event_type = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AgentDailyInsights(Base):
    __tablename__ = "agent_daily_insights"

    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String, nullable=False, index=True)
    analysis_date = Column(DateTime, nullable=False, index=True)
    sessions_analyzed = Column(Integer)
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    avg_score = Column(Float)
    strength_1 = Column(Text)
    strength_2 = Column(Text)
    improvement_1 = Column(Text)
    improvement_2 = Column(Text)
    user_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class IssueCloud(Base):
    __tablename__ = "issue_cloud"

    id = Column(Integer, primary_key=True)
    campaign = Column(String, index=True)
    agent_name = Column(String, index=True, nullable=True)
    survey_id = Column(Integer, index=True, nullable=True)
    phrase = Column(String, index=True)
    value = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True)
    request_id = Column(Integer, index=True, nullable=True)
    campaign = Column(String, index=True)
    created_at = Column(DateTime, index=True)
    raw_payload = Column(JSON, nullable=False)
    evaluated = Column(Boolean, default=False, index=True)
    evaluated_at = Column(DateTime, nullable=True)


def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created.")


if __name__ == "__main__":
    init_db()
