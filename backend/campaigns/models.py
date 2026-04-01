from pydantic import BaseModel
from typing import Optional


class CampaignSummary(BaseModel):
    campaign: str
    survey_id: int
    survey_title: str
    total_sessions: int
    average_score: float
    pass_rate: float
