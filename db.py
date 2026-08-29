from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Text, DateTime, Boolean, Integer, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class IntentRun(Base):
    __tablename__ = "intent_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    session_id: Mapped[str] = mapped_column(String(64), index=True)
    ip_hash: Mapped[str] = mapped_column(String(64), index=True)
    input_hash: Mapped[str] = mapped_column(String(64), index=True)
    raw_text: Mapped[str|None] = mapped_column(Text, nullable=True)
    result_json: Mapped[str|None] = mapped_column(Text, nullable=True)
    compiler_version: Mapped[str] = mapped_column(String(32), index=True)
    provider: Mapped[str] = mapped_column(String(32))
    model: Mapped[str|None] = mapped_column(String(128), nullable=True)
    consent_contribute: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    latency_ms: Mapped[int|None] = mapped_column(Integer, nullable=True)
    input_tokens: Mapped[int|None] = mapped_column(Integer, nullable=True)
    output_tokens: Mapped[int|None] = mapped_column(Integer, nullable=True)

Index("ix_runs_session_created", IntentRun.session_id, IntentRun.created_at)
Index("ix_runs_ip_created", IntentRun.ip_hash, IntentRun.created_at)

class Feedback(Base):
    __tablename__ = "feedback"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    run_id: Mapped[int] = mapped_column(index=True)
    verdict: Mapped[str] = mapped_column(String(32))
    edited_statement: Mapped[str|None] = mapped_column(Text, nullable=True)
    note: Mapped[str|None] = mapped_column(Text, nullable=True)

def init_db():
    Base.metadata.create_all(engine)
