"""
Quality Assurance Project — FastAPI Backend
Run: uvicorn main:app --reload --port 8000
API docs: http://localhost:8000/docs
"""

import os
import sys
import logging

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

sys.path.append(os.path.dirname(__file__))

from config import ALLOWED_ORIGINS
from error_handlers import global_exception_handler
from realtime.ws_manager import manager
from central_db.models import init_db

from routes import (
    qa_results,
    analytics,
    insights,
    agent_insights,
    moments,
    transcript,
    feedback,
    evaluation_insights,
    qa_results_ext,
    trend_prediction,
    anomaly_detection,
    question_analytics,
    agent_forecast,
    reports,
    auth,
)
from agents.router import router as agents_router
from campaigns.router import router as campaigns_router

# ─── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.WARNING, format="%(asctime)s | %(levelname)s | %(message)s")

# ─── App ────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Quality Assurance Project API",
    description="AI-powered QA platform for call centre evaluation — portfolio demo.",
    version="1.0.0",
)

# ─── CORS ───────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Exception handler ──────────────────────────────────────────────────────
app.add_exception_handler(Exception, global_exception_handler)

# ─── DB init ────────────────────────────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    init_db()
    print("✅ Database ready.")

# ─── Routes ─────────────────────────────────────────────────────────────────
app.include_router(auth.router,                    prefix="/api/auth",              tags=["Auth"])
app.include_router(qa_results.router,              prefix="/api/qa",                tags=["QA Results"])
app.include_router(qa_results_ext.router_ext,      prefix="/api/qa",                tags=["QA Results Extended"])
app.include_router(transcript.router_transcript,   prefix="/api/qa",                tags=["Transcript"])
app.include_router(moments.router,                 prefix="/api/qa",                tags=["Moments"])
app.include_router(analytics.router,               prefix="/api/analytics",         tags=["Analytics"])
app.include_router(insights.router,                prefix="/api/insights",          tags=["Insights"])
app.include_router(agent_insights.router,          prefix="/api/insights",          tags=["Agent Insights"])
app.include_router(evaluation_insights.router,     prefix="/api/evaluation-insights", tags=["Evaluation Insights"])
app.include_router(feedback.router,                prefix="/api/feedback",          tags=["Feedback"])
app.include_router(trend_prediction.router,        prefix="/api/analytics",         tags=["Trend Prediction"])
app.include_router(anomaly_detection.router,       prefix="/api/analytics",         tags=["Anomaly Detection"])
app.include_router(question_analytics.router,      prefix="/api/analytics",         tags=["Question Analytics"])
app.include_router(agent_forecast.router,          prefix="/api/analytics",         tags=["Agent Forecast"])
app.include_router(reports.router,                 prefix="/api/reports",           tags=["Reports"])
app.include_router(agents_router,                  prefix="/api/agents",            tags=["Agents"])
app.include_router(campaigns_router,               prefix="/api/campaigns",         tags=["Campaigns"])


# ─── WebSocket ──────────────────────────────────────────────────────────────
@app.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ─── Health check ───────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "project": "Quality Assurance Project"}
