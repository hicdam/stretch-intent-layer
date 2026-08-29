import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("APP_ENV","test")
os.environ.setdefault("DATABASE_URL","sqlite:///test_intent.sqlite3")
os.environ.setdefault("ALLOW_LOCAL_FALLBACK","true")
from app import app

def test_health():
    c=app.test_client(); r=c.get('/api/health'); assert r.status_code==200; assert r.json['ok'] is True

def test_compile_private_by_default():
    c=app.test_client(); r=c.post('/api/compile',json={'text':'make this simpler','contribute':False}); assert r.status_code==200; assert 'strengthened_statement' in r.json['result']

def test_empty_rejected():
    c=app.test_client(); assert c.post('/api/compile',json={'text':''}).status_code==400
