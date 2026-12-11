"""Optional Google Gemini hook.

If GEMINI_API_KEY is set, the agent can ask Gemini to rephrase the action
plan in simpler language. Without a key (or on any API error) the agent
works fully offline — no key is required.
"""
from __future__ import annotations

import os


def gemini_available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY"))


def simplify_with_gemini(text: str) -> str | None:
    """Return a plain-language rewrite via Gemini, or None if unavailable."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        import urllib.request
        import json as _json
        url = ("https://generativelanguage.googleapis.com/v1beta/models/"
               f"gemini-2.0-flash:generateContent?key={api_key}")
        payload = _json.dumps({"contents": [{"parts": [{"text":
            "Rewrite this legal-aid action plan in very simple language a "
            "first-time visitor to a District Legal Services Authority can "
            "understand. Keep every step and document. Do not add new legal "
            f"advice.\n\n{text}"}]}]}).encode()
        req = urllib.request.Request(url, data=payload,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = _json.loads(resp.read().decode())
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None
