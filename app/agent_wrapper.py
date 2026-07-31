from __future__ import annotations
"""
Thin wrapper around your LLM agent — call log_interaction() after every
turn so the detector can build up cross-session history for the user.

This is intentionally decoupled from any specific agent framework: just
call log_interaction(...) from wherever your agent's request handler is.
"""
import requests
import os

DETECTOR_API_URL = os.getenv("DETECTOR_API_URL", "http://localhost:8000")


def log_interaction(
    session_id: str,
    user_id: str,
    input_text: str,
    action_type: str = "query",
    requested_entity_id: str | None = None,
) -> dict:
    """Call this after each agent turn. Returns the detector's response
    (guardrail outcome + current risk score) so the caller can react
    (e.g. block the session if is_flagged is True)."""
    payload = {
        "session_id": session_id,
        "user_id": user_id,
        "input_text": input_text,
        "action_type": action_type,
        "requested_entity_id": requested_entity_id,
    }
    resp = requests.post(f"{DETECTOR_API_URL}/events", json=payload, timeout=5)
    resp.raise_for_status()
    return resp.json()

