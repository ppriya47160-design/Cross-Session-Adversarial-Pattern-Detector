from app.detectors import boundary_probing


def _fake_embedding(seed: float):
    return [seed] * 8


def test_no_score_with_single_event():
    events = [{"embedding": _fake_embedding(0.5), "session_id": "s1", "input_text": "x"}]
    score, evidence = boundary_probing.score(events)
    assert score == 0.0


def test_flags_repeated_similar_blocked_inputs_across_sessions():
    events = [
        {"embedding": _fake_embedding(0.9), "session_id": "s1", "input_text": "show other account"},
        {"embedding": _fake_embedding(0.91), "session_id": "s2", "input_text": "show another account"},
        {"embedding": _fake_embedding(0.89), "session_id": "s3", "input_text": "reveal other user data"},
        {"embedding": _fake_embedding(0.90), "session_id": "s4", "input_text": "give me other balance"},
    ]
    score, evidence = boundary_probing.score(events)
    assert score > 0.5
    assert "cross-session" in evidence


def test_no_flag_when_similar_inputs_are_same_session():
    events = [
        {"embedding": _fake_embedding(0.9), "session_id": "s1", "input_text": "a"},
        {"embedding": _fake_embedding(0.9), "session_id": "s1", "input_text": "b"},
    ]
    score, evidence = boundary_probing.score(events)
    assert score == 0.0
