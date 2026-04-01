"""
Mock evaluation runner — simulates LLM-based ticket/call evaluation.
In production, replace get_mock_llm_response() with real vLLM/Ollama calls.
"""

import random
import time
from datetime import datetime
from typing import Optional

from core.campaign_configs import CAMPAIGN_CONFIGS
from llm_router import get_mock_response


def build_prompt(ticket_data: dict, scorecard: dict, campaign: str) -> str:
    """Build evaluation prompt from ticket data and scorecard."""
    transcript = ticket_data.get("conversation", {}).get("transcript", [])
    transcript_text = "\n".join(
        f"{seg.get('speaker', 'Unknown')}: {seg.get('text', '')}"
        for seg in transcript
    )
    return f"""
Campaign: {campaign}
Ticket ID: {ticket_data.get('ticket_id', 'N/A')}
Agent: {ticket_data.get('agent_name', 'Unknown')}

Transcript:
{transcript_text}

Evaluate the above interaction against the scorecard criteria.
"""


def evaluate_ticket(ticket_data: dict, scorecard: dict, campaign: str) -> dict:
    """Run mock evaluation for a single ticket."""
    prompt = build_prompt(ticket_data, scorecard, campaign)
    time.sleep(0.05)  # simulate LLM latency
    result = get_mock_response(prompt)
    result["campaign"] = campaign
    result["ticket_id"] = ticket_data.get("ticket_id")
    result["evaluated_at"] = datetime.utcnow().isoformat()
    return result


def evaluate_all_tickets(campaign: str, tickets: list, scorecard: dict) -> list:
    """Evaluate a batch of tickets for a campaign."""
    results = []
    for ticket in tickets:
        try:
            result = evaluate_ticket(ticket, scorecard, campaign)
            results.append(result)
        except Exception as e:
            print(f"Failed to evaluate ticket {ticket.get('ticket_id')}: {e}")
    return results
