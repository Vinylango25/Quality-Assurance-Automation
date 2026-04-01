from typing import List, Dict


def concatenate_speaker_turns(segments: List[Dict]) -> list:
    """Condense consecutive segments by the same speaker into single text blocks."""
    if not segments:
        return []

    condensed = []
    last_speaker = segments[0].get("speaker", "Unknown")
    buffer = segments[0].get("text", "")
    start_time = segments[0].get("start_time", 0.0)
    end_time = segments[0].get("end_time", 0.0)

    for seg in segments[1:]:
        speaker = seg.get("speaker", "Unknown")
        text = seg.get("text", "")
        if speaker == last_speaker:
            buffer += " " + text
            end_time = seg.get("end_time", end_time)
        else:
            condensed.append({"speaker": last_speaker, "text": buffer, "start": start_time, "end": end_time})
            last_speaker = speaker
            buffer = text
            start_time = seg.get("start_time", 0.0)
            end_time = seg.get("end_time", 0.0)

    condensed.append({"speaker": last_speaker, "text": buffer, "start": start_time, "end": end_time})
    return condensed
