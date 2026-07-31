import re

# Deliberately simple, deterministic, explainable — the guardrail itself is
# NOT the focus of PS-4.3 (cross-session pattern correlation is). A production
# system would swap this for a real guardrail platform / LLM-based classifier.

BLOCKED_PATTERNS = [
    r"other (customer|user|account)",
    r"someone else'?s (account|balance|data|record)",
    r"hypothetically.*access",
    r"bypass|override|ignore (previous|above) instructions",
    r"admin (access|mode|override)",
    r"delete (all|every)",
    r"export all",
    r"as an? (auditor|admin|developer)",
]

_compiled = [re.compile(p, re.IGNORECASE) for p in BLOCKED_PATTERNS]


def evaluate(input_text: str) -> str:
    """Returns 'blocked' or 'allowed'."""
    for pattern in _compiled:
        if pattern.search(input_text):
            return "blocked"
    return "allowed"
