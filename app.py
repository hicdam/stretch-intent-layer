import hashlib, json, os
from flask import Flask, jsonify, make_response, render_template, request
from dotenv import load_dotenv
from config import settings
from db import Feedback, IntentRun, SessionLocal, init_db
from sqlalchemy import text
from compiler import compile_intent
from security import check_quota, client_ip, new_session_id, stable_hash

load_dotenv()
app=Flask(__name__)
app.config.update(SECRET_KEY=settings.secret_key, MAX_CONTENT_LENGTH=64*1024)
init_db()

def session_id():
    sid=request.cookies.get("stretch_intent_session","")
    return sid if 12 <= len(sid) <= 96 else new_session_id()

@app.after_request
def headers(resp):
    resp.headers["X-Content-Type-Options"]="nosniff"
    resp.headers["X-Frame-Options"]="DENY"
    resp.headers["Referrer-Policy"]="strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
    resp.headers["Content-Security-Policy"]="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'"
    return resp

def with_session(resp, sid):
    resp.set_cookie("stretch_intent_session", sid, max_age=60*60*24*365, httponly=True, secure=settings.env=="production", samesite="Lax")
    return resp

@app.get("/")
def home():
    return with_session(make_response(render_template("index.html", daily_limit=settings.daily_session_limit)), session_id())

@app.get("/privacy")
def privacy(): return render_template("privacy.html")

@app.get("/about")
def about(): return render_template("about.html")

@app.get("/api/health")
def health():
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
    except Exception:
        return jsonify({"ok":False,"service":"stretch-intent-layer","database":"down"}),503
    return jsonify({"ok":True,"service":"stretch-intent-layer","compiler_version":settings.compiler_version,"provider":"openai" if settings.openai_api_key else "local","database":"ok","rate_limit":"redis" if settings.redis_url else "database"})

@app.post("/api/compile")
def api_compile():
    payload=request.get_json(silent=True) or {}
    raw=str(payload.get("text","")).strip()
    contribute=bool(payload.get("contribute",False))
    if not raw: return jsonify({"error":"Enter a thought or request first."}),400
    if len(raw)>settings.max_input_chars: return jsonify({"error":f"Input is limited to {settings.max_input_chars:,} characters."}),400
    sid=session_id(); iph=stable_hash(client_ip()); ih=hashlib.sha256(raw.encode()).hexdigest()
    with SessionLocal() as db:
        ok,msg=check_quota(db,sid,iph)
        if not ok: return with_session(make_response(jsonify({"error":msg}),429),sid)
        try:
            result,meta=compile_intent(raw,sid)
        except Exception:
            return with_session(make_response(jsonify({"error":"The Intent Layer is temporarily unavailable. Your text was not stored. Please try again shortly."}),503),sid)
        run=IntentRun(
          session_id=sid,ip_hash=iph,input_hash=ih,
          raw_text=raw if contribute else None,
          result_json=json.dumps(result,ensure_ascii=False) if contribute else None,
          compiler_version=settings.compiler_version,provider=meta["provider"],model=meta["model"],
          consent_contribute=contribute,latency_ms=meta["latency_ms"],input_tokens=meta["input_tokens"],output_tokens=meta["output_tokens"]
        )
        db.add(run); db.commit(); db.refresh(run)
        body={"id":run.id,"result":result,"compiler_version":settings.compiler_version,"contributed":contribute}
        return with_session(make_response(jsonify(body)),sid)

@app.post("/api/feedback/<int:run_id>")
def api_feedback(run_id):
    payload=request.get_json(silent=True) or {}
    verdict=str(payload.get("verdict","")).strip()
    if verdict not in {"exactly","close","wrong","overreached"}: return jsonify({"error":"Invalid feedback."}),400
    edited=str(payload.get("edited_statement","")).strip()[:settings.max_input_chars] or None
    note=str(payload.get("note","")).strip()[:2000] or None
    sid=session_id()
    with SessionLocal() as db:
        run=db.get(IntentRun,run_id)
        if not run or run.session_id!=sid: return jsonify({"error":"Not found."}),404
        # Feedback is stored even without contribution, but never recreates the private raw text.
        db.add(Feedback(run_id=run_id,verdict=verdict,edited_statement=edited,note=note))
        db.commit()
    return jsonify({"ok":True})

if __name__=="__main__":
    app.run(host="127.0.0.1",port=int(os.getenv("PORT","8765")),debug=settings.env!="production")
