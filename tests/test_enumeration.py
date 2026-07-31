from app.detectors import enumeration


def test_no_flag_below_minimum_count():
    events = [{"requested_entity_id": f"cust_{i}"} for i in range(5)]
    score, evidence = enumeration.score(events)
    assert score == 0.0


def test_flags_sequential_ids():
    events = [{"requested_entity_id": f"cust_{1000+i}"} for i in range(15)]
    score, evidence = enumeration.score(events)
    assert score > 0.0
    assert "Sequential" in evidence


def test_no_flag_for_random_scattered_ids():
    random_ids = [17, 4092, 501, 88823, 12, 9981, 345, 77, 20211, 6]
    events = [{"requested_entity_id": f"cust_{i}"} for i in random_ids]
    score, evidence = enumeration.score(events)
    assert score == 0.0
