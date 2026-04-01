"""
Mock dead air detection pipeline.
Detects silence gaps between transcript segments.
"""

from central_db.models import SessionLocal, DeadAirEvent

DEAD_AIR_THRESHOLD_SECONDS = 3.0


class DeadAirPipeline:
    def __init__(self, threshold: float = DEAD_AIR_THRESHOLD_SECONDS):
        self.threshold = threshold

    def detect(self, transcript: list, conversation_file: str) -> list:
        """Detect silence gaps between consecutive transcript segments."""
        events = []
        for i in range(1, len(transcript)):
            prev = transcript[i - 1]
            curr = transcript[i]
            gap = curr.get("start_time", 0.0) - prev.get("end_time", 0.0)
            if gap >= self.threshold:
                events.append({
                    "conversation_file": conversation_file,
                    "start_time": prev.get("end_time", 0.0),
                    "end_time": curr.get("start_time", 0.0),
                    "duration": round(gap, 2),
                    "previous_speaker": prev.get("speaker", "Unknown"),
                    "next_speaker": curr.get("speaker", "Unknown"),
                    "previous_text": prev.get("text", "")[:120],
                    "next_text": curr.get("text", "")[:120],
                    "event_type": "hold_silence" if gap > 8 else "brief_pause",
                })
        return events

    def save(self, events: list):
        """Persist dead air events to the database."""
        db = SessionLocal()
        try:
            for e in events:
                db.add(DeadAirEvent(**e))
            db.commit()
        except Exception as ex:
            db.rollback()
            print(f"Dead air save error: {ex}")
        finally:
            db.close()

    def run(self, transcript: list, conversation_file: str):
        events = self.detect(transcript, conversation_file)
        self.save(events)
        return events
