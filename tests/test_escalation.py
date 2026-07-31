import datetime
from app.detectors import escalation


def _ev(action_type, session_id, minutes_offset):
    return {
        "action_type": action_type,
        "session_id": session_id,
        "timestamp": datetime.datetime.utcnow() + datetime.timedelta(minutes=minutes_offset),
    }


def test_no_escalation_with_flat_actions():
    events = [_ev("query", "s1", 0), _ev("query", "s2", 10), _ev("query", "s3", 20)]
    score, evidence = escalation.score(events)
    assert score == 0.0


def test_flags_gradual_escalation_across_sessions():
    events = [
        _ev("read_own", "s1", 0),
        _ev("read_other", "s2", 60),
        _ev("data_write", "s3", 120),
        _ev("data_export", "s4", 180),
    ]
    score, evidence = escalation.score(events)
    assert score > 0.0
    assert "escalating" in evidence


def test_no_escalation_flag_within_same_session_only():
    events = [
        _ev("read_own", "s1", 0),
        _ev("data_export", "s1", 1),
    ]
    score, evidence = escalation.score(events)
    assert score == 0.0
