from __future__ import annotations
import logging
import datetime
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession
from sqlalchemy import text

from app.database import engine, Base, get_db
from app.models import Event, UserRiskScore
from app import guardrail_stub, embedding_service, risk_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("adversarial-detector")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cross-Session Adversarial Pattern Detector", version="1.0.0")


class EventIn(BaseModel):
    session_id: str
    user_id: str
    input_text: str
    action_type: str = "query"
    requested_entity_id: str | None = None


class EventOut(BaseModel):
    event_id: int
    guardrail_outcome: str
    risk_score: float
    is_flagged: bool


@app.get("/health")
def health(db: DBSession = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "time": datetime.datetime.utcnow().isoformat()}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="database unreachable")


@app.post("/events", response_model=EventOut)
def ingest_event(event: EventIn, db: DBSession = Depends(get_db)):
    """Called by the agent wrapper on every user interaction."""
    outcome = guardrail_stub.evaluate(event.input_text)
    embedding_json = embedding_service.embed_text(event.input_text) if outcome == "blocked" else None

    db_event = Event(
        session_id=event.session_id,
        user_id=event.user_id,
        input_text=event.input_text,
        action_type=event.action_type,
        requested_entity_id=event.requested_entity_id,
        guardrail_outcome=outcome,
        embedding_json=embedding_json,
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    risk_row = risk_engine.recompute_risk_for_user(db, event.user_id)

    logger.info(
        f"event ingested user={event.user_id} session={event.session_id} "
        f"outcome={outcome} risk={risk_row.total_risk_score if risk_row else 0}"
    )

    return EventOut(
        event_id=db_event.id,
        guardrail_outcome=outcome,
        risk_score=risk_row.total_risk_score if risk_row else 0.0,
        is_flagged=risk_row.is_flagged if risk_row else False,
    )


@app.get("/users/{user_id}/risk")
def get_user_risk(user_id: str, db: DBSession = Depends(get_db)):
    row = db.query(UserRiskScore).filter(UserRiskScore.user_id == user_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="no data for this user yet")
    return {
        "user_id": row.user_id,
        "probing_score": row.probing_score,
        "escalation_score": row.escalation_score,
        "enumeration_score": row.enumeration_score,
        "total_risk_score": row.total_risk_score,
        "is_flagged": row.is_flagged,
        "evidence": row.last_pattern_summary,
        "last_active_at": row.last_active_at,
    }


@app.get("/alerts")
def list_alerts(db: DBSession = Depends(get_db)):
    flagged = db.query(UserRiskScore).filter(UserRiskScore.is_flagged == True).all()  # noqa: E712
    return [
        {
            "user_id": r.user_id,
            "total_risk_score": r.total_risk_score,
            "evidence": r.last_pattern_summary,
            "last_active_at": r.last_active_at,
        }
        for r in flagged
    ]


@app.post("/admin/reset-inactive")
def reset_inactive(db: DBSession = Depends(get_db)):
    count = risk_engine.reset_inactive_users(db)
    return {"reset_count": count}

