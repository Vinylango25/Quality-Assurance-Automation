from pydantic import BaseModel
from typing import Optional, List


class AgentSummary(BaseModel):
    agent_name: str
    employee_id: Optional[str] = None
    team: Optional[str] = None
    location: Optional[str] = None
    total_evaluations: int = 0
    average_score: Optional[float] = None
    last_evaluated_at: Optional[str] = None


class AgentDetail(BaseModel):
    agent_name: str
    total_sessions: int
    average_score: float
    pass_rate: float
    campaign: Optional[str] = None
