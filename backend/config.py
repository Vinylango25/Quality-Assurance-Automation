"""
Configuration for Quality Assurance Project.
Uses SQLite for simplicity — swap DATABASE_URL in .env for PostgreSQL.
"""

import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

ENV = os.getenv("ENV", "development")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./qa_tool.db")
SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))
INSIGHTS_SAMPLE_SIZE = int(os.getenv("INSIGHTS_SAMPLE_SIZE", 10))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:4200").split(",")

# Campaigns
CAMPAIGNS = {
    "ALPHA": {"survey_id": 1001, "title": "Inbound Support Quality Scorecard"},
    "BETA":  {"survey_id": 1002, "title": "Claims Processing Quality Scorecard"},
    "GAMMA": {"survey_id": 1003, "title": "Retention & Renewals Quality Scorecard"},
}
