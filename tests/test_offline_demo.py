"""Offline synthetic demo boundary; no students, documents, model or tool calls."""
import asyncio
import builtins
import importlib.util
from pathlib import Path
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app.main import app, DemoBoundary, NOTICE

PATH="/api/v1/chat"

def test_capability_and_health_never_claim_seating_or_models():
    c=TestClient(app)
    root=c.get("/").json()
    assert root["status"]=="offline_demo"
    assert root["seating_enabled"] is False
    assert root["retained"] is False
    assert c.get("/health").json()["provider"]=="not_run"


def test_stateless_deterministic_demo_disregards_tool_and_session_requests():
    c=TestClient(app)
    for message in ("hello","allocate hypothetical rooms","use a paid model","run an external tool"):
        result=c.post(PATH,json={"message":message,"session_id":"synthetic-session-id","use_rag":True})
        assert result.status_code==200
        data=result.json()
        assert data["answer"]==NOTICE
        assert data["session_id"]==""
        assert data["context_docs"] is None and data["tool_outputs"] is None
        assert data["tokens"] is None and data["sentiment"] is None
        assert not data["seating_enabled"] and not data["retained"]
        assert "synthetic-session-id" not in result.text
        assert result.headers["Cache-Control"]=="no-store"


def test_legacy_private_data_and_provider_features_are_unmounted():
    c=TestClient(app)
    for path in ("/api/v1/history/synthetic-id","/api/v1/sessions","/api/v1/documents"):
        assert c.get(path).status_code==503
    for path in ("/api/v1/upload","/api/v1/feedback","/api/v1/voice/transcribe","/api/v1/voice/synthesize","/api/v1/voice/chat"):
        assert c.post(path,json={}).status_code==503


def test_validation_does_not_echo_rejected_text_or_extra_tool_fields():
    c=TestClient(app)
    for body in ({"message":" "},{"message":"synthetic-fixture-marker"*100},
                 {"message":"fixture","tool":"synthetic-fixture-marker"}):
        response=c.post(PATH,json=body)
        assert response.status_code==422
        assert "synthetic-fixture-marker" not in response.text


def test_rate_limit_body_limit_and_no_length_stream():
    fixture=FastAPI()
    hits=[]
    @fixture.post("/work")
    def work():
        hits.append(True)
        return {"ok":True}
    fixture.add_middleware(DemoBoundary,limit=2,max_bytes=5)
    c=TestClient(fixture)
    assert c.post("/work",content=b"123456").status_code==413
    assert c.post("/work",content=b"12").status_code==200
    assert c.post("/work",content=b"12").status_code==429
    assert len(hits)==1
    frames=iter([{"type":"http.request","body":b"123","more_body":True},{"type":"http.request","body":b"456","more_body":False}])
    async def receive():
        return next(frames)
    sent=[]
    async def send(message):
        sent.append(message)
    async def forbidden_app(scope,receive,send):
        raise AssertionError("Oversized request reached application")
    middleware=DemoBoundary(forbidden_app,max_bytes=5,timeout=.01)
    asyncio.run(middleware({"type":"http","path":"/work","method":"POST","headers":[]},receive,send))
    assert sent[0]["status"]==413
    sent.clear()
    async def stalled():
        await asyncio.sleep(1)
    asyncio.run(middleware({"type":"http","path":"/work","method":"POST","headers":[]},stalled,send))
    assert sent[0]["status"]==408


def test_serverless_import_failure_returns_only_generic_diagnostics():
    site=Path(__file__).resolve().parents[1]/"api"/"index.py"
    spec=importlib.util.spec_from_file_location("test_demo_fallback",site)
    module=importlib.util.module_from_spec(spec)
    original=builtins.__import__
    def fail_app(name,*args,**kwargs):
        if name=="app.main":
            raise RuntimeError("synthetic-private-marker")
        return original(name,*args,**kwargs)
    with patch("builtins.__import__",side_effect=fail_app):
        spec.loader.exec_module(module)
    response=TestClient(module.app).get("/api/private-fixture")
    assert response.status_code==503
    assert response.json()=={"status":"unavailable","detail":"Demo backend unavailable."}
