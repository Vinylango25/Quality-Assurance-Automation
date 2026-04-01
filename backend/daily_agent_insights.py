"""
Daily agent insights generator — produces AI-style strengths/improvements per agent.
Uses mock responses instead of a real LLM.
"""

import random
from datetime import datetime, timedelta
from central_db.models import SessionLocal, QASession, AgentDailyInsights

STRENGTHS = [
    "Consistently demonstrates strong empathy and active listening skills.",
    "Excellent at resolving issues on first contact without escalation.",
    "Maintains a professional and calm tone even with frustrated customers.",
    "Thorough in verifying customer identity and following compliance steps.",
    "Proactively offers additional help and closes calls professionally.",
    "Clear and concise communication throughout the interaction.",
    "Strong product knowledge demonstrated across all evaluated calls.",
]

IMPROVEMENTS = [
    "Should reduce average handle time by being more concise in explanations.",
    "Needs to improve accuracy when reading required compliance disclosures.",
    "Should ask more probing questions to fully understand customer issues.",
    "Could improve empathy statements when customers express frustration.",
    "Needs to document call outcomes more consistently in the system.",
    "Should confirm customer understanding before closing the interaction.",
    "Needs to follow the opening script more consistently.",
]


def generate_insights_for_agent(agent_name: str, sessions: list) -> dict:
    """Generate mock insights for an agent based on their recent sessions."""
    if not sessions:
        return {}
    avg_score = sum(s.average_score or 0 for s in sessions) / len(sessions)
    return {
        "agent_name": agent_name,
        "sessions_analyzed": len(sessions),
        "avg_score": round(avg_score, 3),
        "strength_1": random.choice(STRENGTHS),
        "strength_2": random.choice([s for s in STRENGTHS]),
        "improvement_1": random.choice(IMPROVEMENTS),
        "improvement_2": random.choice([i for i in IMPROVEMENTS]),
    }


def process_agent(agent_name: str, db=None):
    """Generate and save daily insights for a single agent."""
    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True
    try:
        cutoff = datetime.utcnow() - timedelta(days=7)
        sessions = db.query(QASession).filter(
            QASession.agent_name == agent_name,
            QASession.conversation_date >= cutoff,
        ).all()

        if not sessions:
            return

        data = generate_insights_for_agent(agent_name, sessions)
        insight = AgentDailyInsights(
            agent_name=agent_name,
            analysis_date=datetime.utcnow(),
            sessions_analyzed=data["sessions_analyzed"],
            period_start=cutoff,
            period_end=datetime.utcnow(),
            avg_score=data["avg_score"],
            strength_1=data["strength_1"],
            strength_2=data["strength_2"],
            improvement_1=data["improvement_1"],
            improvement_2=data["improvement_2"],
        )
        db.add(insight)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Insights error for {agent_name}: {e}")
    finally:
        if close_db:
            db.close()


def run_all_agents():
    """Run insights generation for all agents."""
    db = SessionLocal()
    try:
        agents = [r[0] for r in db.query(QASession.agent_name).distinct().all()]
        for agent in agents:
            process_agent(agent, db)
        print(f"Insights generated for {len(agents)} agents.")
    finally:
        db.close()


if __name__ == "__main__":
    run_all_agents()
