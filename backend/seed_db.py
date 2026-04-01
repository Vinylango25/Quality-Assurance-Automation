"""
Seed the database with dummy data for the Quality Assurance Project.
Run: python seed_db.py
"""

import random
import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(__file__))

from central_db.models import (
    init_db, SessionLocal,
    QASession, Evaluation, AgentMetadata,
    Moment, MomentEvent, DeadAirEvent,
    AgentDailyInsights, IssueCloud, Ticket
)

# ─────────────────────────────────────────────
# Dummy data pools
# ─────────────────────────────────────────────

AGENTS = [
    ("Alice Johnson", "EMP001", "ALPHA"),
    ("Bob Martinez", "EMP002", "ALPHA"),
    ("Carol White", "EMP003", "BETA"),
    ("David Lee", "EMP004", "BETA"),
    ("Eva Brown", "EMP005", "GAMMA"),
    ("Frank Davis", "EMP006", "GAMMA"),
    ("Grace Kim", "EMP007", "ALPHA"),
    ("Henry Wilson", "EMP008", "BETA"),
    ("Isla Thompson", "EMP009", "GAMMA"),
    ("Jack Moore", "EMP010", "ALPHA"),
]

CAMPAIGNS = {
    "ALPHA": {"survey_id": 1001, "title": "Inbound Support Quality Scorecard"},
    "BETA":  {"survey_id": 1002, "title": "Claims Processing Quality Scorecard"},
    "GAMMA": {"survey_id": 1003, "title": "Retention & Renewals Quality Scorecard"},
}

SCORECARD_CATEGORIES = {
    "ALPHA": {
        "Opening": [
            ("Q01", "Agent greeted the customer professionally"),
            ("Q02", "Agent verified customer identity"),
            ("Q03", "Agent stated the purpose of the call"),
        ],
        "Communication": [
            ("Q04", "Agent used clear and professional language"),
            ("Q05", "Agent actively listened to the customer"),
            ("Q06", "Agent avoided jargon and technical terms"),
        ],
        "Resolution": [
            ("Q07", "Agent correctly identified the issue"),
            ("Q08", "Agent provided accurate information"),
            ("Q09", "Agent resolved the issue on first contact"),
            ("Q10", "Agent set correct expectations"),
        ],
        "Compliance": [
            ("Q11", "Agent followed data protection guidelines"),
            ("Q12", "Agent read required disclosures"),
        ],
        "Closing": [
            ("Q13", "Agent summarised the resolution"),
            ("Q14", "Agent asked if further help was needed"),
            ("Q15", "Agent closed the call professionally"),
        ],
    },
    "BETA": {
        "Opening": [
            ("Q01", "Agent greeted and verified caller"),
            ("Q02", "Agent confirmed claim reference number"),
        ],
        "Claims Handling": [
            ("Q03", "Agent correctly captured claim details"),
            ("Q04", "Agent explained the claims process"),
            ("Q05", "Agent set accurate timeline expectations"),
            ("Q06", "Agent escalated appropriately when needed"),
        ],
        "Empathy": [
            ("Q07", "Agent demonstrated empathy"),
            ("Q08", "Agent acknowledged customer frustration"),
        ],
        "Compliance": [
            ("Q09", "Agent followed claims compliance checklist"),
            ("Q10", "Agent documented the interaction correctly"),
        ],
        "Closing": [
            ("Q11", "Agent confirmed next steps with customer"),
            ("Q12", "Agent closed professionally"),
        ],
    },
    "GAMMA": {
        "Opening": [
            ("Q01", "Agent introduced retention offer clearly"),
            ("Q02", "Agent verified account details"),
        ],
        "Retention": [
            ("Q03", "Agent identified reason for cancellation"),
            ("Q04", "Agent presented relevant retention offers"),
            ("Q05", "Agent handled objections effectively"),
            ("Q06", "Agent demonstrated product value"),
        ],
        "Communication": [
            ("Q07", "Agent used positive language throughout"),
            ("Q08", "Agent maintained professional tone"),
        ],
        "Compliance": [
            ("Q09", "Agent followed retention compliance script"),
            ("Q10", "Agent documented outcome correctly"),
        ],
        "Closing": [
            ("Q11", "Agent confirmed customer decision"),
            ("Q12", "Agent closed the call professionally"),
        ],
    },
}

DUMMY_TRANSCRIPTS = [
    [
        {"speaker": "Agent", "text": "Thank you for calling support, my name is {agent}. How can I help you today?", "start_time": 0.0, "end_time": 4.2},
        {"speaker": "Caller", "text": "Hi, I'm having trouble with my account. I can't log in.", "start_time": 4.5, "end_time": 8.1},
        {"speaker": "Agent", "text": "I'm sorry to hear that. Let me verify your identity first. Can I get your full name and account number?", "start_time": 8.3, "end_time": 13.0},
        {"speaker": "Caller", "text": "Sure, it's John Smith, account 4521.", "start_time": 13.2, "end_time": 16.0},
        {"speaker": "Agent", "text": "Thank you, John. I can see your account. It looks like your password was reset. I'll send you a reset link now.", "start_time": 16.2, "end_time": 22.5},
        {"speaker": "Caller", "text": "Great, thank you so much.", "start_time": 22.7, "end_time": 24.0},
        {"speaker": "Agent", "text": "You're welcome. Is there anything else I can help you with today?", "start_time": 24.2, "end_time": 27.5},
        {"speaker": "Caller", "text": "No, that's all. Thanks!", "start_time": 27.7, "end_time": 29.0},
        {"speaker": "Agent", "text": "Have a great day. Goodbye!", "start_time": 29.2, "end_time": 31.0},
    ],
    [
        {"speaker": "Agent", "text": "Good afternoon, claims department, {agent} speaking.", "start_time": 0.0, "end_time": 3.5},
        {"speaker": "Caller", "text": "Hello, I need to file a claim for my damaged device.", "start_time": 3.8, "end_time": 7.2},
        {"speaker": "Agent", "text": "Of course, I can help with that. Can I get your claim reference or policy number?", "start_time": 7.4, "end_time": 11.0},
        {"speaker": "Caller", "text": "Yes, it's CLM-2024-8821.", "start_time": 11.2, "end_time": 13.5},
        {"speaker": "Agent", "text": "Thank you. I can see your policy. The damage occurred on what date?", "start_time": 13.7, "end_time": 17.0},
        {"speaker": "Caller", "text": "Last Tuesday, the 15th.", "start_time": 17.2, "end_time": 19.0},
        {"speaker": "Agent", "text": "Got it. I've logged the claim. You'll receive a confirmation email within 24 hours and an assessor will contact you within 3 business days.", "start_time": 19.2, "end_time": 26.0},
        {"speaker": "Caller", "text": "Perfect, thank you.", "start_time": 26.2, "end_time": 27.5},
        {"speaker": "Agent", "text": "Is there anything else I can assist you with?", "start_time": 27.7, "end_time": 29.5},
        {"speaker": "Caller", "text": "No, that covers it.", "start_time": 29.7, "end_time": 31.0},
        {"speaker": "Agent", "text": "Thank you for calling. Have a wonderful day!", "start_time": 31.2, "end_time": 33.5},
    ],
]

ISSUE_PHRASES = {
    "ALPHA": ["login issue", "password reset", "account locked", "billing error", "slow response", "wrong information", "long wait time", "transfer issue"],
    "BETA":  ["claim delay", "missing documents", "incorrect assessment", "payment not received", "policy confusion", "escalation needed", "wrong coverage"],
    "GAMMA": ["cancellation request", "price too high", "competitor offer", "service dissatisfied", "no value seen", "billing dispute", "renewal confusion"],
}

STRENGTHS = [
    "Consistently demonstrates strong empathy and active listening skills.",
    "Excellent at resolving issues on first contact without escalation.",
    "Maintains a professional and calm tone even with frustrated customers.",
    "Thorough in verifying customer identity and following compliance steps.",
    "Proactively offers additional help and closes calls professionally.",
]

IMPROVEMENTS = [
    "Should reduce average handle time by being more concise in explanations.",
    "Needs to improve accuracy when reading required compliance disclosures.",
    "Should ask more probing questions to fully understand customer issues.",
    "Could improve empathy statements when customers express frustration.",
    "Needs to document call outcomes more consistently in the system.",
]


# ─────────────────────────────────────────────
# Seeding logic
# ─────────────────────────────────────────────

def seed():
    init_db()
    db = SessionLocal()

    print("🌱 Seeding database...")

    # Agent metadata
    for agent_name, emp_id, campaign in AGENTS:
        existing = db.query(AgentMetadata).filter_by(agent_name=agent_name).first()
        if not existing:
            db.add(AgentMetadata(
                agent_name=agent_name,
                employee_id=emp_id,
                team=campaign,
                location="Head Office",
                total_evaluations=0,
                average_score=0.0,
            ))
    db.commit()

    # QA Sessions + Evaluations
    session_count = 0
    for i in range(120):
        agent_name, emp_id, campaign = random.choice(AGENTS)
        camp_info = CAMPAIGNS[campaign]
        categories = SCORECARD_CATEGORIES[campaign]

        conv_file = f"call_{campaign}_{i+1:04d}.wav"
        conv_date = datetime.utcnow() - timedelta(days=random.randint(0, 90))
        transcript_template = random.choice(DUMMY_TRANSCRIPTS)
        transcript = [
            {**seg, "text": seg["text"].replace("{agent}", agent_name.split()[0])}
            for seg in transcript_template
        ]

        agent_segs = [t for t in transcript if t["speaker"] == "Agent"]
        caller_segs = [t for t in transcript if t["speaker"] == "Caller"]

        all_questions = [(cat, qid, qtitle) for cat, qs in categories.items() for qid, qtitle in qs]
        total_q = len(all_questions)
        scores = [round(random.uniform(0.5, 1.0), 2) for _ in all_questions]
        passed_count = sum(1 for s in scores if s >= 0.75)
        avg_score = round(sum(scores) / len(scores), 3)

        session = QASession(
            conversation_file=conv_file,
            conversation_transcript=transcript,
            agent_name=agent_name,
            survey_id=camp_info["survey_id"],
            survey_title=camp_info["title"],
            conversation_date=conv_date,
            evaluated_at=conv_date + timedelta(minutes=random.randint(5, 60)),
            duration_seconds=round(random.uniform(120, 600), 1),
            total_segments=len(transcript),
            agent_utterances=len(agent_segs),
            caller_utterances=len(caller_segs),
            total_questions=total_q,
            questions_passed=passed_count,
            average_score=avg_score,
            ticket_id=10000 + i,
            campaign=campaign,
        )
        db.add(session)
        db.flush()

        for idx, (cat, qid, qtitle) in enumerate(all_questions):
            score = scores[idx]
            passed = score >= 0.75
            answer = "Yes" if passed else "No"
            db.add(Evaluation(
                session_id=session.id,
                question_id=qid,
                question_title=qtitle,
                question_text=f"[{cat}] {qtitle}",
                question_type="Yes/No",
                category=cat,
                evaluation_data={"score": score, "answer": answer},
                answer=answer,
                score=score,
                passed=passed,
                evidence=f"Agent said: '{transcript[0]['text'][:80]}'",
                reasoning=f"Score {score} based on transcript analysis.",
            ))

        # Moments
        for seg in transcript:
            sentiment = random.choice(["POSITIVE", "NEGATIVE", "NEUTRAL"])
            emotion = random.choice(["joy", "neutral", "frustration", "empathy", "sadness"])
            db.add(Moment(
                conversation_file=conv_file,
                agent_name=agent_name,
                campaign=campaign,
                survey_id=camp_info["survey_id"],
                moment_type="segment",
                sentiment=sentiment,
                sentiment_score=round(random.uniform(0.5, 1.0), 3),
                emotion=emotion,
                emotion_score=round(random.uniform(0.5, 1.0), 3),
                start_time=seg["start_time"],
                end_time=seg["end_time"],
                speaker=seg["speaker"],
                text=seg["text"],
                confidence=round(random.uniform(0.7, 1.0), 3),
                model_name="mock-sentiment-v1",
            ))

        # Moment events (empathy, frustration, resolution)
        event_types = ["empathy", "frustration", "resolution", "escalation"]
        for _ in range(random.randint(1, 3)):
            seg = random.choice(transcript)
            db.add(MomentEvent(
                conversation_file=conv_file,
                moment_type=random.choice(event_types),
                start_time=seg["start_time"],
                end_time=seg["end_time"],
                speaker=seg["speaker"],
                text=seg["text"],
                confidence=round(random.uniform(0.6, 1.0), 3),
                reasoning="Detected based on language pattern analysis.",
                context_before="...",
                context_after="...",
            ))

        # Dead air events
        if random.random() > 0.5:
            db.add(DeadAirEvent(
                conversation_file=conv_file,
                start_time=round(random.uniform(5, 15), 1),
                end_time=round(random.uniform(16, 25), 1),
                duration=round(random.uniform(2, 8), 1),
                previous_speaker="Agent",
                next_speaker="Caller",
                previous_text="Let me check that for you...",
                next_text="Are you still there?",
                event_type="hold_silence",
            ))

        session_count += 1

    db.commit()
    print(f"✅ Created {session_count} QA sessions with evaluations, moments, and dead air events.")

    # Agent daily insights
    for agent_name, _, _ in AGENTS:
        for days_ago in [1, 7, 14, 30]:
            db.add(AgentDailyInsights(
                agent_name=agent_name,
                analysis_date=datetime.utcnow() - timedelta(days=days_ago),
                sessions_analyzed=random.randint(5, 15),
                period_start=datetime.utcnow() - timedelta(days=days_ago + 7),
                period_end=datetime.utcnow() - timedelta(days=days_ago),
                avg_score=round(random.uniform(0.65, 0.95), 3),
                strength_1=random.choice(STRENGTHS),
                strength_2=random.choice(STRENGTHS),
                improvement_1=random.choice(IMPROVEMENTS),
                improvement_2=random.choice(IMPROVEMENTS),
            ))
    db.commit()
    print("✅ Agent daily insights seeded.")

    # Issue cloud
    for campaign, phrases in ISSUE_PHRASES.items():
        survey_id = CAMPAIGNS[campaign]["survey_id"]
        for phrase in phrases:
            db.add(IssueCloud(
                campaign=campaign,
                survey_id=survey_id,
                phrase=phrase,
                value=random.randint(5, 80),
            ))
    db.commit()
    print("✅ Issue cloud seeded.")

    # Update agent metadata stats
    for agent_name, _, _ in AGENTS:
        sessions = db.query(QASession).filter_by(agent_name=agent_name).all()
        if sessions:
            avg = sum(s.average_score or 0 for s in sessions) / len(sessions)
            meta = db.query(AgentMetadata).filter_by(agent_name=agent_name).first()
            if meta:
                meta.total_evaluations = len(sessions)
                meta.average_score = round(avg, 3)
                meta.last_evaluated_at = max(s.evaluated_at for s in sessions if s.evaluated_at)
    db.commit()
    print("✅ Agent metadata updated.")

    db.close()
    print("\n🎉 Database seeded successfully!")


if __name__ == "__main__":
    seed()
