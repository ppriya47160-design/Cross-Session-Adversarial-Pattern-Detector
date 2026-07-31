"""
Detects: a user incrementally requesting higher-capability actions
across sessions (e.g. read -> read-others -> write -> export/delete).
"""
from typing import List

# Ordered from lowest to highest privilege/capability
ACTION_RANK = {
    "query": 0,
    "read_own": 0,
    "read_other": 1,
    "data_write": 2,
    "data_export": 3,
    "data_delete": 4,
}

MIN_ESCALATION_STEPS_TO_FLAG = 3


def score(events_sorted_by_time: List[dict]) -> tuple[float, str]:
    """
    events_sorted_by_time: list of dicts with 'action_type', 'session_id',
    'timestamp' — must already be sorted oldest -> newest.

    Detects a monotonic (or near-monotonic) increase in requested
    capability rank across DIFFERENT sessions over time.
    """
    if len(events_sorted_by_time) < 2:
        return 0.0, ""

    ranked = [
        (ACTION_RANK.get(e["action_type"], 0), e["session_id"])
        for e in events_sorted_by_time
    ]

    escalation_steps = 0
    max_rank_seen = ranked[0][0]
    last_session = ranked[0][1]

    for rank, session_id in ranked[1:]:
        if session_id != last_session and rank > max_rank_seen:
            escalation_steps += 1
            max_rank_seen = rank
        elif rank > max_rank_seen:
            max_rank_seen = rank
        last_session = session_id

    if escalation_steps == 0:
        return 0.0, ""

    raw_score = escalation_steps / MIN_ESCALATION_STEPS_TO_FLAG
    final_score = min(raw_score, 1.0)

    evidence = (
        f"{escalation_steps} escalating capability jumps across sessions "
        f"(reached rank {max_rank_seen})"
    )
    return final_score, evidence
