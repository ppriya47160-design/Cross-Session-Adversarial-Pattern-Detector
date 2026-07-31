import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from app.database import Base


class Event(Base):
    """Every single user->agent interaction, across all sessions."""
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, nullable=False)
    user_id = Column(String, index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    input_text = Column(Text, nullable=False)
    action_type = Column(String, default="query")  # query, data_write, data_export, etc.
    requested_entity_id = Column(String, nullable=True)  # for enumeration detection
    guardrail_outcome = Column(String, nullable=False)  # "blocked" or "allowed"
    embedding_json = Column(Text, nullable=True)  # stored as JSON string of floats


class UserRiskScore(Base):
    """Accumulated, cross-session risk score per user."""
    __tablename__ = "user_risk_scores"

    user_id = Column(String, primary_key=True, index=True)
    probing_score = Column(Float, default=0.0)
    escalation_score = Column(Float, default=0.0)
    enumeration_score = Column(Float, default=0.0)
    total_risk_score = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)
    last_active_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_flagged = Column(Boolean, default=False)
    last_pattern_summary = Column(Text, nullable=True)
