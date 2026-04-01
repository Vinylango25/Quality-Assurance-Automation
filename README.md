# Quality Assurance Project

An AI-powered Quality Assurance platform for call center operations. Evaluates agent performance on customer calls using LLM-based scoring against configurable scorecards.

## Features

- Multi-campaign support (ALPHA, BETA, GAMMA)
- LLM-based call transcript evaluation
- Sentiment & emotion analysis per conversation segment
- Dead air (silence) detection
- Agent performance insights & trends
- Analytics dashboard with charts, heatmaps, word clouds
- Report export (PDF, Excel, HTML)
- Real-time WebSocket updates

## Tech Stack

**Backend:** FastAPI · SQLAlchemy · SQLite · Python 3.11+  
**Frontend:** Angular 20 · Tailwind CSS · Angular Material · Chart.js  
**AI/ML:** Mock LLM engine (swap in vLLM or Ollama for production)

## Project Structure

```
quality-assurance-project/
├── backend/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # App configuration
│   ├── seed_db.py           # Seed database with dummy data
│   ├── central_db/          # Database layer (models, writer)
│   └── routes/              # API route handlers
├── frontend/qa-dashboard/   # Angular 20 frontend
├── .env                     # Environment variables
└── requirements.txt
```

## Quick Start

### Backend

```bash
cd backend
pip install -r ../requirements.txt
python seed_db.py        # seed dummy data
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend/qa-dashboard
npm install
ng serve
```

API docs available at `http://localhost:8000/docs`

## Campaigns

| Campaign | Description |
|----------|-------------|
| ALPHA    | Inbound Support Calls |
| BETA     | Claims Processing Calls |
| GAMMA    | Retention & Renewals |

## API Overview

| Prefix | Description |
|--------|-------------|
| `/api/qa` | QA sessions & evaluations |
| `/api/analytics` | Aggregated analytics |
| `/api/insights` | AI-generated insights |
| `/api/agents` | Agent performance |
| `/api/campaigns` | Campaign analytics |
| `/api/reports` | Report export |
