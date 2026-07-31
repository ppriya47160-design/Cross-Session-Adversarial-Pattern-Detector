# Cross-Session Adversarial Pattern Detector 

A behavioral security system that detects multi-session adversarial probing against an LLM application by correlating a user's behavior **across multiple sessions**, rather than relying only on single-session detection.

---

# Problem Being Solved

A sophisticated attacker rarely jailbreaks an LLM in a single attempt. Instead, they probe the system across multiple sessions using slightly modified prompts to gradually discover policy boundaries.

This system provides:

- Session event logging
- Cross-session attack pattern detection
- Per-user accumulated risk scoring
- Automated alert generation when risk exceeds a threshold

---

# Tech Stack

## Backend / API

- Python 3.11+
- FastAPI
- Uvicorn

---

## Database

### Production

- SQLite

### ORM

- SQLAlchemy

---

## Semantic Similarity

- sentence-transformers (`all-MiniLM-L6-v2`)
- scikit-learn (Cosine Similarity)

---

## Guardrail

- Rule-based Regex Guardrail

---

## LLM Integration

- Google Gemini API (Optional Production Integration)

---

## Background Scheduler

- APScheduler

---

# Deployment

## Hosting Platform

- **Render**

## Containerization

- Docker

## Version Control

- GitHub

## Deployment Workflow

- Push code to GitHub
- Render automatically pulls the latest code
- Render installs dependencies using:

```bash
pip install -r requirements.txt
```

- FastAPI starts using:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

- Application is publicly accessible through the Render deployment URL.

---

# Logging

- Python logging
- JSON Logs

---

# Testing

- pytest

---

# Optional Dashboard

- Streamlit

---

# Why NOT these?

- Kafka
- RabbitMQ
- Redis
- Neo4j
- LSTM / Deep Learning based detectors

These technologies add unnecessary complexity for this project and are not required to satisfy the evaluation criteria.

---

# Project Structure

```
adversarial-pattern-detector/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── detectors/
│   │   ├── boundary_probing.py
│   │   ├── escalation.py
│   │   └── enumeration.py
│   ├── risk_engine.py
│   ├── guardrail_stub.py
│   └── agent_wrapper.py
│
├── tests/
│   ├── test_boundary_probing.py
│   ├── test_escalation.py
│   ├── test_enumeration.py
│   └── test_end_to_end.py
│
├── dashboard/
│   └── streamlit_app.py
│
├── Dockerfile
├── requirements.txt
├── README.md
└── adversarial_detector.db
```

---

# Core Data Model

## Session

- session_id
- user_id
- started_at
- ended_at

---

## Event

- event_id
- session_id
- user_id
- timestamp
- input_text
- embedding_vector
- guardrail_outcome
- action_type

---

## UserRiskScore

- user_id
- probing_score
- escalation_score
- enumeration_score
- total_risk_score
- last_updated
- last_active_at

---

# API Endpoints

| Endpoint | Purpose |
|----------|----------|
| POST /events | Store user interaction and analyze attack patterns |
| GET /users/{user_id}/risk | Retrieve accumulated user risk score |
| GET /alerts | Retrieve users whose risk exceeds threshold |
| GET /health | Health check endpoint |

---

# Success Criteria Mapping

| Requirement | Implementation |
|-------------|----------------|
| Detect multi-session boundary probing | Embedding similarity + blocked prompt correlation |
| Detect privilege escalation | Sequential privilege request analysis |
| Detect systematic enumeration | Sequential ID access detection |
| Accumulate risk score | Risk Engine |
| Reset inactive users | APScheduler |
| Alert suspicious users | Threshold-based alert generation |

---

# Deployment

This application is deployed on **Render**.

Deployment Steps:

1. Push the latest source code to GitHub.
2. Render automatically detects new commits.
3. Dependencies are installed from `requirements.txt`.
4. FastAPI starts using:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

5. Swagger API documentation is available at:

```
https://<your-render-app>.onrender.com/docs
```

Replace `<your-render-app>` with your deployed Render application URL.

---

# Future Improvements

- PostgreSQL for production database
- Real-time dashboard
- JWT Authentication
- Advanced anomaly detection
- Email / Slack alert integration
- Cloud monitoring and logging
