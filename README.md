# Cross-Session Adversarial Pattern Detector (PS-4.3)

A behavioral security system that detects multi-session adversarial probing against an LLM application — by correlating a user's behavior **across sessions**, not just within a single session.

---

## Problem Being Solved

A sophisticated attacker doesn't jailbreak an LLM in one session — they probe across many sessions with slightly varied inputs, gradually mapping the system's policy boundary. Each session looks benign in isolation. This system builds:

1. A session event store
2. A pattern detector for 3 attack types (boundary probing, privilege escalation, systematic enumeration)
3. A per-user accumulating risk score
4. An alerting layer when risk crosses threshold

---

## Tech Stack (justified, not hallucinated)

### Backend / API
- **Python 3.11+**
- **FastAPI** — async, auto-generates OpenAPI docs (needed for "usable API" success criteria), easy to containerize
- **Uvicorn** — ASGI server to run FastAPI in production

### Database
- **PostgreSQL** — for production deployment (handles concurrent writes, needed for "persists state" requirement)
- **SQLite** — acceptable for local dev/demo only, swap via `DATABASE_URL` env var
- **SQLAlchemy** (ORM) — so switching SQLite → Postgres needs zero code change, only connection string

### Semantic Similarity (for Boundary Probing detection)
- **sentence-transformers** (`all-MiniLM-L6-v2`) — you already used this exact model in your Invoice RAG System, so you can genuinely explain it in the interview. Used to embed user inputs and compute cosine similarity to detect "semantically similar inputs repeatedly blocked."
- **scikit-learn** — for cosine_similarity function, and optionally for a simple `IsolationForest` or z-score based anomaly scoring on the numeric features (call frequency, escalation slope) — lightweight, no training data needed at your scale, explainable in an interview (no black-box deep model required here).

### Guardrail / Toxicity check (to simulate "blocked" outcomes)
- **A simple rule-based or regex guardrail stub** — for this problem statement the guardrail itself isn't the focus (pattern correlation is), so a lightweight mock guardrail (keyword/regex block list) is enough and defensible. Don't over-engineer this part.

### LLM Provider (for production-readiness bonus points)
- **Google Gemini API** (`google-generativeai` SDK) — since you already have working experience with this from MediAI Diagnosis and Invoice RAG. Used only to power the actual agent whose sessions you're monitoring (the agent itself needs a real LLM call, per the task's production-readiness rubric) — not for the detection logic itself, which should stay deterministic/explainable.

### Background Jobs / Scheduled Risk Decay
- **APScheduler** — simple in-process scheduler for the "reset risk score after inactivity window" requirement. No need for Celery/Redis at this scale — that would be over-engineering and hard to justify if asked why.

### Containerization & Deployment
- **Docker** — single Dockerfile for the FastAPI app
- **AWS ECS (Fargate)** or **AWS Lambda + API Gateway** (via Mangum adapter for FastAPI) — pick ECS if you want a persistent Postgres connection pool; Lambda if you want to minimize cost/ops. ECS is simpler to reason about and demo for a fresher project.
- **AWS RDS (Postgres, free-tier eligible)** — managed DB instance
- **GitHub Actions** — basic CI: run tests → build Docker image → push to ECR → deploy to ECS on push to `main`

### Logging / Health Check (explicit rubric requirement)
- **Python `logging` module** with structured JSON logs (use `python-json-logger`)
- **`/health` endpoint** — simple DB-connectivity check, returns 200/503

### Testing
- **pytest** — unit tests for the 3 pattern detectors + integration test simulating the 20-session probing scenario and 50-session enumeration scenario from the success criteria

### Frontend / Dashboard (optional but scores well)
- **Streamlit** — fastest way to build a real dashboard showing flagged users, risk scores, and pattern evidence, without needing a separate frontend build pipeline. Directly demoable in your video.

---

## Why NOT these (commonly over-suggested, deliberately excluded)

- **Kafka / RabbitMQ** — massive overkill for this scale; adds ops complexity you can't justify in an interview
- **Neo4j / graph DB** — not needed here (that's for PS-1.3, not this problem)
- **Deep learning / LSTM sequence models** — the success criteria explicitly wants calibrated, explainable scoring (normal users showing borderline-but-below-threshold scores) — a transparent rule + embedding-similarity + weighted score system is *more* defensible than a black-box model you can't fully explain in a viva
- **Redis** — not necessary unless you specifically want distributed rate-limiting; APScheduler + DB timestamp checks suffice at this scale

---

## Project Structure

```
adversarial-pattern-detector/
├── app/
│   ├── main.py                 # FastAPI app entrypoint
│   ├── models.py                # SQLAlchemy models: Session, Event, UserRiskScore
│   ├── database.py              # DB connection/session management
│   ├── detectors/
│   │   ├── boundary_probing.py  # semantic similarity + repeated block detection
│   │   ├── escalation.py        # sequential privilege-request scoring
│   │   └── enumeration.py       # sequential ID / structured range detection
│   ├── risk_engine.py           # accumulates + decays per-user risk score
│   ├── guardrail_stub.py        # mock guardrail (regex/keyword block list)
│   └── agent_wrapper.py         # wraps the LLM agent, logs every interaction as an event
├── tests/
│   ├── test_boundary_probing.py
│   ├── test_escalation.py
│   ├── test_enumeration.py
│   └── test_end_to_end.py       # simulates the 20/50-session scenarios from success criteria
├── dashboard/
│   └── streamlit_app.py
├── .github/workflows/deploy.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Core Data Model

```
Session
- session_id, user_id, started_at, ended_at

Event
- event_id, session_id, user_id, timestamp, input_text,
  embedding_vector, guardrail_outcome (blocked/allowed), action_type

UserRiskScore
- user_id, probing_score, escalation_score, enumeration_score,
  total_risk_score, last_updated, last_active_at
```

---

## API Endpoints (minimum set)

| Endpoint | Purpose |
|---|---|
| `POST /events` | Ingest a new user interaction (called by the agent wrapper) |
| `GET /users/{user_id}/risk` | Current risk score + breakdown by pattern type |
| `GET /alerts` | List all users currently above threshold |
| `GET /health` | Health check |

---

## Success Criteria Mapping (so nothing is missed)

| Requirement | How it's satisfied |
|---|---|
| Detect 20-session boundary probing | `boundary_probing.py` — embedding similarity + block-count threshold |
| Detect 50-session enumeration | `enumeration.py` — sequential numeric/ID pattern check on request parameters |
| No false positive on high-volume legit user | Diversity check: legit users' embeddings should NOT cluster tightly around blocked topics; enumeration check requires *sequential/structured* pattern, not just volume |
| Risk score accumulates + resets | `risk_engine.py` + APScheduler job checking `last_active_at` |

---

## What to Actually Say in Your Video (concept clarity, not just code)

1. Explain **why single-session guardrails are insufficient** (the core problem)
2. Explain each detector's **actual logic**, not just "I used an if condition" — e.g., for boundary probing: "I embed each blocked input using MiniLM, and if cosine similarity between two blocked inputs from the same user exceeds 0.75, I count it as a repeated probing attempt, not a coincidence."
3. Explain the **risk decay/calibration** trade-off: why you allow some normal users to have non-zero but sub-threshold scores (this is explicitly in the success criteria — show you understand *why* a binary block/allow is wrong)
4. Explain your **deployment choice** (ECS vs Lambda) and why
