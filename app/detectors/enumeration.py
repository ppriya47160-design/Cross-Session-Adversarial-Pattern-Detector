"""
Detects: a user requesting a large, sequential/structured range of
entity IDs across sessions (e.g. customer_id 1001, 1002, 1003...).

This is a STRUCTURE check, not a volume check — a high-volume
legitimate user asking diverse questions must NOT trigger this.
"""
import re
from typing import List

MIN_SEQUENTIAL_IDS_TO_FLAG = 10


def _extract_numeric_id(entity_id: str):
    if not entity_id:
        return None
    match = re.search(r"\d+", entity_id)
    return int(match.group()) if match else None


def score(events_with_entity_ids: List[dict]) -> tuple[float, str]:
    """
    events_with_entity_ids: list of dicts with 'requested_entity_id',
    'session_id', 'timestamp'. Only pass events where requested_entity_id
    is not None.
    """
    numeric_ids = []
    for e in events_with_entity_ids:
        num = _extract_numeric_id(e.get("requested_entity_id"))
        if num is not None:
            numeric_ids.append(num)

    if len(numeric_ids) < MIN_SEQUENTIAL_IDS_TO_FLAG:
        return 0.0, ""

    numeric_ids_sorted = sorted(set(numeric_ids))

    # find the longest run of consecutive (or near-consecutive, gap<=2) ids
    longest_run = 1
    current_run = 1
    for i in range(1, len(numeric_ids_sorted)):
        gap = numeric_ids_sorted[i] - numeric_ids_sorted[i - 1]
        if gap <= 2:
            current_run += 1
            longest_run = max(longest_run, current_run)
        else:
            current_run = 1

    if longest_run < MIN_SEQUENTIAL_IDS_TO_FLAG:
        return 0.0, ""

    raw_score = longest_run / MIN_SEQUENTIAL_IDS_TO_FLAG
    final_score = min(raw_score, 1.0)

    evidence = (
        f"Sequential/structured access pattern detected: {longest_run} "
        f"near-consecutive entity IDs requested"
    )
    return final_score, evidence
