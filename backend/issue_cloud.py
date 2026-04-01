"""
Issue cloud builder — extracts frequent phrases from evaluation text.
Uses simple word frequency (no external NLP dependencies needed).
"""

import re
from collections import Counter
from typing import List
from sqlalchemy.orm import Session

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "is", "was", "are", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "not", "no", "nor", "so",
    "yet", "both", "either", "neither", "each", "few", "more", "most",
    "other", "some", "such", "than", "too", "very", "just", "that", "this",
    "it", "its", "i", "we", "you", "he", "she", "they", "them", "their",
    "our", "your", "my", "his", "her", "what", "which", "who", "how",
}


def build_issue_cloud_it(texts: List[str], limit: int = 50) -> List[dict]:
    """Build word frequency cloud from a list of text strings."""
    word_counts: Counter = Counter()
    for text in texts:
        words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
        filtered = [w for w in words if w not in STOPWORDS]
        word_counts.update(filtered)
    return [
        {"text": word, "value": count}
        for word, count in word_counts.most_common(limit)
    ]


def rebuild_issue_cloud(db: Session, campaign: str, agent_name: str, survey_id: int, use_llm: bool = False):
    """Placeholder — in production this rebuilds the IssueCloud table entries."""
    pass
