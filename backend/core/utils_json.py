import re
import json


def extract_json_from_response(text: str):
    """Extract the first valid JSON object from an LLM response string."""
    if not text:
        return None
    text = re.sub(r"```(?:json)?", "", text, flags=re.I).strip()
    decoder = json.JSONDecoder()
    idx = 0
    while idx < len(text):
        try:
            obj, _ = decoder.raw_decode(text[idx:])
            return obj
        except json.JSONDecodeError:
            idx += 1
    return None
