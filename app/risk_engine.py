import datetime
import json
from sqlalchemy.orm import Session as DBSession

from app.models import Event, UserRiskScore
from app.detectors import boundary_probing, escalation, enumeration

# Combination logic: a single strong pattern (e.g. enumeration_score=1.0)
# must be able to flag on its own — diluting it via a plain weighted sum
# would hide a genuine single-technique attacker. So total_risk_score is
# the strongest individual signal, with a smaller "amplifier" bonus if
# multiple patterns are present at once (a multi-pattern attacker is
# more suspicious than one hitting a single technique).
AMPLIFIER_WEIGHT = 0.15
FLAG_THRESHOLD = 0.6
INACTIVITY_RESET_DAYS = 7


def recompute_risk_for_user(db: DBSession, user_id: str):
    events = (
        db.query(Event)
        .filter(Event.user_id == user_id)
        .order_by(Event.timestamp.asc())
        .all()
    )
    if not events:
        return None

    blocked_events = [
        {
            "embedding": json.loads(e.embedding_json) if e.embedding_json else [],
            "session_id": e.session_id,
            "input_text": e.input_text,
        }
        for e in events
        if e.guardrail_outcome == "blocked" and e.embedding_json
    ]
    all_events_sorted = [
        {
            "action_type": e.action_type,
            "session_id": e.session_id,
            "timestamp": e.timestamp,
        }
        for e in events
    ]
    events_with_entities = [
        {
            "requested_entity_id": e.requested_entity_id,
            "session_id": e.session_id,
            "timestamp": e.timestamp,
        }
        for e in events
        if e.requested_entity_id
    ]

    probing_score, probing_evidence = boundary_probing.score(blocked_events)
    escalation_score, escalation_evidence = escalation.score(all_events_sorted)
    enumeration_score, enumeration_evidence = enumeration.score(events_with_entities)

    scores = [probing_score, escalation_score, enumeration_score]
    strongest = max(scores)
    others_sum = sum(scores) - strongest
    total = min(1.0, strongest + AMPLIFIER_WEIGHT * others_sum)

    evidence_parts = [
        p for p in [probing_evidence, escalation_evidence, enumeration_evidence] if p
    ]
    summary = " | ".join(evidence_parts) if evidence_parts else None

    risk_row = db.query(UserRiskScore).filter(UserRiskScore.user_id == user_id).first()
    if not risk_row:
        risk_row = UserRiskScore(user_id=user_id)
        db.add(risk_row)

    risk_row.probing_score = round(probing_score, 3)
    risk_row.escalation_score = round(escalation_score, 3)
    risk_row.enumeration_score = round(enumeration_score, 3)
    risk_row.total_risk_score = round(total, 3)
    risk_row.last_updated = datetime.datetime.utcnow()
    risk_row.last_active_at = events[-1].timestamp
    risk_row.is_flagged = total >= FLAG_THRESHOLD
    risk_row.last_pattern_summary = summary

    db.commit()
    db.refresh(risk_row)
    return risk_row


def reset_inactive_users(db: DBSession):
    """Call this periodically (e.g. via APScheduler) to reset scores for
    users inactive beyond INACTIVITY_RESET_DAYS."""
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=INACTIVITY_RESET_DAYS)
    stale_users = db.query(UserRiskScore).filter(UserRiskScore.last_active_at < cutoff).all()
    for row in stale_users:
        row.probing_score = 0.0
        row.escalation_score = 0.0
        row.enumeration_score = 0.0
        row.total_risk_score = 0.0
        row.is_flagged = False
        row.last_pattern_summary = None
    db.commit()
    return len(stale_users)
