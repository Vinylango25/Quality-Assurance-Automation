from fastapi import Query


class GlobalFilters:
    """Shared query filters used across analytics, reports, and QA routes."""
    def __init__(
        self,
        start: str | None = Query(None, description="Start date YYYY-MM-DD"),
        end: str | None = Query(None, description="End date YYYY-MM-DD"),
        agent_name: str | None = Query(None, description="Agent name"),
        survey_id: str | None = Query(None, description="Survey ID"),
        campaign: str | None = Query(None, description="Campaign: ALPHA, BETA, GAMMA"),
    ):
        self.start = start
        self.end = end
        self.agent_name = agent_name
        self.survey_id = survey_id
        self.campaign = campaign
