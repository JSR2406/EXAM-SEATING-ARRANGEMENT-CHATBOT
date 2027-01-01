"""Serverless entrypoint with generic diagnostics only."""
import sys
from pathlib import Path

BACKEND_DIR=Path(__file__).parent.parent/"backend"
sys.path.insert(0,str(BACKEND_DIR))
try:
    from app.main import app
except Exception:
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse
    app=FastAPI(title="Conversational demo unavailable",debug=False)
    @app.api_route("/{path:path}",methods=["GET","POST","PUT","PATCH","DELETE"])
    def unavailable(path: str):
        return JSONResponse({"status":"unavailable","detail":"Demo backend unavailable."},status_code=503)
