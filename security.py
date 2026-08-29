import hashlib, secrets
from datetime import datetime, timezone, timedelta
from flask import request
from sqlalchemy import func, select
from config import settings
from db import IntentRun

def stable_hash(value: str) -> str:
    return hashlib.sha256((settings.hash_salt + "|" + value).encode()).hexdigest()

def client_ip() -> str:
    forwarded=request.headers.get("X-Forwarded-For","")
    return (forwarded.split(",")[0].strip() if forwarded else request.remote_addr or "unknown")

def new_session_id() -> str:
    return secrets.token_urlsafe(24)

def _redis_quota(session_id: str, ip_hash: str):
    if not settings.redis_url: return None
    try:
        import redis
        r=redis.Redis.from_url(settings.redis_url, socket_connect_timeout=1, socket_timeout=1, decode_responses=True)
        # 24h fixed-window counters are deliberately simple and predictable for a free alpha.
        sk=f"intent:quota:s:{session_id}"; ik=f"intent:quota:i:{ip_hash}"; ck=f"intent:cool:{session_id}"
        if r.exists(ck): return False, "Please wait a moment before compiling again."
        with r.pipeline() as pipe:
            pipe.incr(sk); pipe.ttl(sk); pipe.incr(ik); pipe.ttl(ik); vals=pipe.execute()
        sc, sttl, ic, ittl = int(vals[0]), int(vals[1]), int(vals[2]), int(vals[3])
        if sttl < 0: r.expire(sk, 86400)
        if ittl < 0: r.expire(ik, 86400)
        if sc > settings.daily_session_limit: return False, f"Free daily limit reached ({settings.daily_session_limit}). Try again tomorrow."
        if ic > settings.daily_ip_limit: return False, "This network has reached today's free usage limit."
        r.set(ck,"1",ex=max(1,settings.min_seconds_between_requests))
        return True, None
    except Exception:
        return None

def check_quota(db, session_id: str, ip_hash: str):
    rq=_redis_quota(session_id, ip_hash)
    if rq is not None: return rq
    now=datetime.now(timezone.utc); day=now-timedelta(hours=24)
    session_count=db.scalar(select(func.count()).select_from(IntentRun).where(IntentRun.session_id==session_id, IntentRun.created_at>=day)) or 0
    ip_count=db.scalar(select(func.count()).select_from(IntentRun).where(IntentRun.ip_hash==ip_hash, IntentRun.created_at>=day)) or 0
    last=db.scalar(select(func.max(IntentRun.created_at)).where(IntentRun.session_id==session_id))
    if session_count >= settings.daily_session_limit: return False, f"Free daily limit reached ({settings.daily_session_limit}). Try again tomorrow."
    if ip_count >= settings.daily_ip_limit: return False, "This network has reached today's free usage limit."
    if last:
        if last.tzinfo is None: last=last.replace(tzinfo=timezone.utc)
        if (now-last).total_seconds() < settings.min_seconds_between_requests: return False, "Please wait a moment before compiling again."
    return True, None
