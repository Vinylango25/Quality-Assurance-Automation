"""
Mock sentiment service — simulates sentiment/emotion analysis on transcripts.
In production, replace with real HuggingFace model inference.
"""

import random
from datetime import datetime
from central_db.models import SessionLocal, Moment

SENTIMENTS = ["POSITIVE", "NEGATIVE", "NEUTRAL"]
EMOTIONS = ["joy", "neutral", "frustration", "empathy", "sadness", "anger", "surprise"]


def analyze_segment(text: str, speaker: str) -> dict:
    """Mock sentiment + emotion analysis for a single transcript segment."""
    sentiment = random.choices(SENTIMENTS, weights=[0.5, 0.2, 0.3])[0]
    emotion = random.choices(EMOTIONS, weights=[0.3, 0.25, 0.15, 0.15, 0.05, 0.05, 0.05])[0]
    return {
        "sentiment": sentiment,
        "sentiment_score": round(random.uniform(0.6, 0.99), 3),
        "emotion": emotion,
        "emotion_score": round(random.uniform(0.55, 0.99), 3),
    }


def trigger_sentiment(session_id: int, conversation_file: str, transcript: list,
                       campaign: str, survey_id: int, agent_name: str):
    """Analyze all transcript segments and persist Moment records."""
    db = SessionLocal()
    try:
        for seg in transcript:
            analysis = analyze_segment(seg.get("text", ""), seg.get("speaker", "Agent"))
            moment = Moment(
                conversation_file=conversation_file,
                agent_name=agent_name,
                campaign=campaign,
                survey_id=survey_id,
                moment_type="segment",
                sentiment=analysis["sentiment"],
                sentiment_score=analysis["sentiment_score"],
                emotion=analysis["emotion"],
                emotion_score=analysis["emotion_score"],
                start_time=seg.get("start_time", 0.0),
                end_time=seg.get("end_time", 0.0),
                speaker=seg.get("speaker", "Agent"),
                text=seg.get("text", ""),
                confidence=round(random.uniform(0.7, 1.0), 3),
                model_name="mock-sentiment-v1",
            )
            db.add(moment)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Sentiment service error: {e}")
    finally:
        db.close()
