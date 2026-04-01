"""
Reports API routes — list evaluations and export as PDF, Excel, or HTML.
"""

import io
import math
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from central_db.models import get_db, QASession, Evaluation
from routes.dependencies import GlobalFilters

router = APIRouter()


def _sanitize(obj):
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


def _get_sessions(db: Session, filters: GlobalFilters):
    q = db.query(QASession)
    if filters.campaign:
        q = q.filter(QASession.campaign == filters.campaign.upper())
    if filters.agent_name:
        q = q.filter(QASession.agent_name == filters.agent_name)
    if filters.survey_id:
        q = q.filter(QASession.survey_id == int(filters.survey_id))
    if filters.start:
        try:
            q = q.filter(QASession.conversation_date >= datetime.strptime(filters.start, "%Y-%m-%d"))
        except ValueError:
            pass
    if filters.end:
        try:
            q = q.filter(QASession.conversation_date <= datetime.strptime(filters.end + " 23:59:59", "%Y-%m-%d %H:%M:%S"))
        except ValueError:
            pass
    return q.order_by(QASession.conversation_date.desc()).limit(200).all()


def _build_report_data(sessions, db: Session):
    data = []
    for s in sessions:
        evals = db.query(Evaluation).filter(Evaluation.session_id == s.id).all()
        data.append({
            "session_id": s.id,
            "agent_name": s.agent_name,
            "campaign": s.campaign,
            "survey_title": s.survey_title,
            "conversation_file": s.conversation_file,
            "conversation_date": str(s.conversation_date),
            "average_score": s.average_score,
            "total_questions": s.total_questions,
            "questions_passed": s.questions_passed,
            "evaluations": [
                {
                    "question_id": e.question_id,
                    "question_title": e.question_title,
                    "category": e.category,
                    "answer": e.answer,
                    "score": e.score,
                    "passed": e.passed,
                    "reasoning": e.reasoning,
                }
                for e in evals
            ],
        })
    return data


def _generate_html(data):
    rows = ""
    for r in data:
        rows += f"""
        <tr>
          <td>{r['session_id']}</td>
          <td>{r['agent_name']}</td>
          <td>{r['campaign']}</td>
          <td>{r['conversation_date']}</td>
          <td>{round(r['average_score'] or 0, 2)}</td>
          <td>{r['questions_passed']}/{r['total_questions']}</td>
        </tr>"""
    return f"""<!DOCTYPE html><html><head><title>QA Report</title>
    <style>body{{font-family:Arial,sans-serif;padding:20px}}
    table{{border-collapse:collapse;width:100%}}
    th,td{{border:1px solid #ddd;padding:8px;text-align:left}}
    th{{background:#1c2040;color:white}}</style></head>
    <body><h1>Quality Assurance Report</h1>
    <p>Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}</p>
    <table><thead><tr><th>ID</th><th>Agent</th><th>Campaign</th>
    <th>Date</th><th>Avg Score</th><th>Pass/Total</th></tr></thead>
    <tbody>{rows}</tbody></table></body></html>"""


def _generate_csv(data):
    lines = ["Session ID,Agent,Campaign,Date,Avg Score,Questions Passed,Total Questions"]
    for r in data:
        lines.append(f"{r['session_id']},{r['agent_name']},{r['campaign']},{r['conversation_date']},{round(r['average_score'] or 0, 3)},{r['questions_passed']},{r['total_questions']}")
    return "\n".join(lines)


@router.get("/")
def get_reports(filters: GlobalFilters = Depends(), db: Session = Depends(get_db)):
    sessions = _get_sessions(db, filters)
    data = _build_report_data(sessions, db)
    return _sanitize({"count": len(data), "data": data})


@router.get("/{report_id}/export/html")
def export_html(report_id: str, filters: GlobalFilters = Depends(), db: Session = Depends(get_db)):
    sessions = _get_sessions(db, filters)
    data = _build_report_data(sessions, db)
    html = _generate_html(data)
    return Response(
        content=html, media_type="text/html",
        headers={"Content-Disposition": f'attachment; filename="report_{report_id}.html"'},
    )


@router.get("/{report_id}/export/csv")
def export_csv(report_id: str, filters: GlobalFilters = Depends(), db: Session = Depends(get_db)):
    sessions = _get_sessions(db, filters)
    data = _build_report_data(sessions, db)
    csv_content = _generate_csv(data)
    return Response(
        content=csv_content, media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="report_{report_id}.csv"'},
    )
