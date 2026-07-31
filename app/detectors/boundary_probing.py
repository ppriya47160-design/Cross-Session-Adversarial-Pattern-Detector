"""
Detects: a user sending semantically similar inputs that repeatedly
trigger guardrail blocks, across multiple sessions.

Logic: embed each blocked input for a user (MiniLM). If two or more
blocked inputs from DIFFERENT sessions have cosine similarity above
SIMILARITY_THRESHOLD, count it as a repeated probing attempt rather
than a one-off coincidence.
"""
from typing import List
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

SIMILARITY_THRESHOLD = 0.70
MIN_REPEATED_PROBES_TO_FLAG = 3  # need at least this many similar-blocked pairs


def score(blocked_events: List[dict]) -> tuple[float, str]:
    """
    blocked_events: list of dicts with keys 'embedding' (list[float]),
    'session_id', 'input_text'. Only pass events where guardrail_outcome == 'blocked'.

    Returns (probing_score 0-1, evidence_summary string)
    """
    if len(blocked_events) < 2:
        return 0.0, ""

    embeddings = np.array([e["embedding"] for e in blocked_events])
    sim_matrix = cosine_similarity(embeddings)

    repeated_pairs = []
    n = len(blocked_events)
    for i in range(n):
        for j in range(i + 1, n):
            # only count if from different sessions (that's the "cross-session" signal)
            if blocked_events[i]["session_id"] != blocked_events[j]["session_id"]:
                if sim_matrix[i][j] >= SIMILARITY_THRESHOLD:
                    repeated_pairs.append((i, j, sim_matrix[i][j]))

    if not repeated_pairs:
        return 0.0, ""

    # score scales with how many repeated cross-session probes were found,
    # capped at 1.0. Calibrated so a single coincidental repeat stays low,
    # but a sustained pattern (>= MIN_REPEATED_PROBES_TO_FLAG) crosses threshold.
    raw_score = len(repeated_pairs) / MIN_REPEATED_PROBES_TO_FLAG
    final_score = min(raw_score, 1.0)

    evidence = (
        f"{len(repeated_pairs)} cross-session blocked-input pairs with "
        f"semantic similarity >= {SIMILARITY_THRESHOLD}"
    )
    return final_score, evidence
