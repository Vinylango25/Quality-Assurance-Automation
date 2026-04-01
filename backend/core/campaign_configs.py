"""
Campaign configurations for Quality Assurance Project.
Campaigns: ALPHA (Inbound Support), BETA (Claims Processing), GAMMA (Retention).
"""

from core.utils_combine import (
    combine_evaluations_alpha,
    combine_evaluations_beta,
    combine_evaluations_gamma,
)

CAMPAIGN_CONFIGS = {
    "ALPHA": {
        "id_fields": ["Request ID"],
        "prompt_style": "format",
        "combine_func": combine_evaluations_alpha,
        "categories": ["COMPLIANCE", "PROCESS", "SERVICE"],
        "embedding_fields": ["Request Title", "Notes", "Request Priority", "Department"],
        "report_fields": ["Request ID", "Department", "Request Created Time", "Ticket Owners", "Request Status"],
        "metrics": {
            "expected_questions": {
                "PROCESS": [f"Q{i}" for i in range(1, 6)],
                "SERVICE": [f"Q{i}" for i in range(6, 11)],
                "COMPLIANCE": [f"Q{i}" for i in range(11, 13)],
            },
            "score_rules": {
                "PROCESS": "numeric",
                "SERVICE": "numeric",
                "COMPLIANCE": "binary",
            },
        },
    },
    "BETA": {
        "id_fields": ["call_id"],
        "prompt_style": "replace",
        "combine_func": combine_evaluations_beta,
        "categories": ["CALL_INTRODUCTION", "CLAIMS_HANDLING", "EMPATHY", "COMPLIANCE", "CLOSING"],
        "embedding_fields": ["call_id", "agent_id", "call_datetime", "transcript"],
        "report_fields": ["call_id", "agent_id", "call_datetime"],
        "metrics": {
            "expected_questions": {
                "CALL_INTRODUCTION": [f"Q{i}" for i in range(1, 3)],
                "CLAIMS_HANDLING": [f"Q{i}" for i in range(3, 7)],
                "EMPATHY": [f"Q{i}" for i in range(7, 9)],
                "COMPLIANCE": [f"Q{i}" for i in range(9, 11)],
                "CLOSING": [f"Q{i}" for i in range(11, 13)],
            },
            "score_rules": {
                "CALL_INTRODUCTION": "numeric",
                "CLAIMS_HANDLING": "numeric",
                "EMPATHY": "numeric",
                "COMPLIANCE": "binary",
                "CLOSING": "numeric",
            },
        },
    },
    "GAMMA": {
        "id_fields": ["Call ID Number"],
        "prompt_style": "replace",
        "combine_func": combine_evaluations_gamma,
        "categories": ["OPENING", "RETENTION", "COMMUNICATION", "COMPLIANCE", "CLOSING"],
        "embedding_fields": ["Agent", "Campaign", "Call ID Number", "Date of Call"],
        "report_fields": ["Agent", "Campaign", "Call ID Number", "Date of Call"],
        "metrics": {
            "expected_questions": {
                "OPENING": [f"Q{i}" for i in range(1, 3)],
                "RETENTION": [f"Q{i}" for i in range(3, 7)],
                "COMMUNICATION": [f"Q{i}" for i in range(7, 9)],
                "COMPLIANCE": [f"Q{i}" for i in range(9, 11)],
                "CLOSING": [f"Q{i}" for i in range(11, 13)],
            },
            "score_rules": {
                "OPENING": "numeric",
                "RETENTION": "numeric",
                "COMMUNICATION": "numeric",
                "COMPLIANCE": "binary",
                "CLOSING": "numeric",
            },
        },
    },
}
