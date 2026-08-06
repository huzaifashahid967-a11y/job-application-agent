import json
import re


def extract_json(raw_text):
    """
    Parses JSON out of an LLM response, tolerating the common formatting
    slips models make: wrapping the JSON in ```json ... ``` fences, adding
    a sentence of prose before/after it, or stray whitespace.

    Returns a dict, or None if no valid JSON could be found — callers
    should log this case rather than silently swallowing it (a bare
    `except: return "Unknown"` is how the extraction silently failed on
    every request before this fix).
    """
    if not raw_text:
        return None

    text = raw_text.strip()

    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                return None
        return None
