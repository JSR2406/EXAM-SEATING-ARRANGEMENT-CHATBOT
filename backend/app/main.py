"""Stateless conversational UI demo; no seating or model integration."""
from collections import deque
import asyncio
import secrets
import hmac
import os
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from .seating import SeatingRequest, allocate
from .seating_preview import preview_page

NOTICE = ("This chat route is a general conversational UI prototype, separate from a provisional private synthetic seating reviewer preview. "
          "No AI model, RAG, student allocation, file processing, voice or session storage is active.")

class DemoChatRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    message: str = Field(min_length=1,max_length=1000)
    session_id: str | None = Field(None,max_length=128)
    use_rag: bool = False

class SeatingReviewGate:
    """Server-side reviewer credential; never embed this key in browser code."""
    def __init__(self,app):
        self.app=app
    async def __call__(self,scope,receive,send):
        if scope["type"]!="http" or not scope.get("path","").startswith("/api/v1/seating/"):
            return await self.app(scope,receive,send)
        key=os.getenv("SEATING_REVIEW_KEY","")
        if len(key)<32:
            return await JSONResponse({"detail":"Private seating review unavailable."},status_code=503,
                                      headers={"Cache-Control":"no-store"})(scope,receive,send)
        values=[value for name,value in scope.get("headers",()) if name.lower()==b"x-seating-review-key"]
        if len(values)!=1 or not hmac.compare_digest(values[0],key.encode("utf-8")):
            return await JSONResponse({"detail":"Private seating review required."},status_code=401,
                                      headers={"Cache-Control":"no-store"})(scope,receive,send)
        inner=dict(scope)
        inner["headers"]=[(name,value) for name,value in scope.get("headers",()) if name.lower()!=b"x-seating-review-key"]
        return await self.app(inner,receive,send)

class DemoBoundary:
    def __init__(self,app,limit=30,period=60,max_bytes=8192,timeout=5):
        self.app=app
        self.limit=limit
        self.period=period
        self.max_bytes=max_bytes
        self.timeout=timeout
        self.requests=deque()

    async def __call__(self,scope,receive,send):
        if scope["type"]!="http" or scope.get("path") in ("/","/health"):
            return await self.app(scope,receive,send)
        now=time.monotonic()
        while self.requests and now-self.requests[0]>=self.period:
            self.requests.popleft()
        if len(self.requests)>=self.limit:
            return await JSONResponse({"detail":"Demo request limit reached."},status_code=429,
                                      headers={"Retry-After":"60","Cache-Control":"no-store"})(scope,receive,send)
        self.requests.append(now)
        if scope.get("method") not in ("POST","PUT","PATCH","DELETE"):
            return await self.app(scope,receive,send)
        max_bytes=32*1024 if scope.get('path')=='/api/v1/seating/allocate' else self.max_bytes
        lengths=[value for name,value in scope.get("headers",()) if name.lower()==b"content-length"]
        encodings=[value for name,value in scope.get("headers",()) if name.lower()==b"content-encoding"]
        if len(lengths)>1 or any(len(value)>12 or not value.isdigit() for value in lengths):
            return await JSONResponse({"detail":"Invalid request length."},status_code=400)(scope,receive,send)
        if lengths and int(lengths[0])>max_bytes:
            return await JSONResponse({"detail":"Demo request too large."},status_code=413)(scope,receive,send)
        if encodings and encodings!=[b"identity"]:
            return await JSONResponse({"detail":"Compressed requests unsupported."},status_code=415)(scope,receive,send)
        async def collect():
            total=0
            chunks=[]
            while True:
                message=await receive()
                if message["type"]=="http.disconnect":
                    raise ConnectionError()
                chunk=message.get("body",b"")
                total+=len(chunk)
                if total>max_bytes:
                    raise OverflowError()
                if chunk:
                    chunks.append(chunk)
                if not message.get("more_body",False):
                    return b"".join(chunks)
        try:
            body=await asyncio.wait_for(collect(),self.timeout)
        except asyncio.TimeoutError:
            return await JSONResponse({"detail":"Demo request timed out."},status_code=408)(scope,receive,send)
        except OverflowError:
            return await JSONResponse({"detail":"Demo request too large."},status_code=413)(scope,receive,send)
        except ConnectionError:
            return
        served=False
        async def replay():
            nonlocal served
            if not served:
                served=True
                return {"type":"http.request","body":body,"more_body":False}
            return await receive()
        await self.app(scope,replay,send)

app=FastAPI(title="Conversational UI Prototype — offline demo",version="0.2.0",debug=False)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
                   allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["Content-Type"])

@app.middleware("http")
async def no_store(request: Request,call_next):
    response=await call_next(request)
    response.headers["Cache-Control"]="no-store"
    response.headers["X-Content-Type-Options"]="nosniff"
    return response

app.add_middleware(DemoBoundary)
app.add_middleware(SeatingReviewGate)

@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request,exc: RequestValidationError):
    # Never echo input text or identifiers back in validation errors.
    return JSONResponse({"detail":"Invalid demo request."},status_code=422,
                        headers={"Cache-Control":"no-store"})

@app.get("/")
def root():
    return {"status":"offline_demo","message":NOTICE,"seating_enabled":False,"retained":False,
            "endpoints":{"chat":"/api/v1/chat","health":"/health"},
            "provisional_seating_review":"/api/v1/seating/preview"}

@app.get("/health")
def health_check():
    return {"status":"healthy","mode":"offline_demo","provider":"not_run","seating_enabled":False}

@app.post("/api/v1/chat")
def chat(request: DemoChatRequest):
    start=time.perf_counter()
    if not request.message.strip():
        raise HTTPException(status_code=422,detail="Invalid demo request.")
    # Deliberately ignore caller session ID and do not return user text. There is
    # no data storage, retrieval, tool invocation, model call or exam allocation.
    return {
        "session_id":"","message_id":secrets.randbelow(2**31-1)+1,
        "answer":NOTICE,"context_docs":None,"tool_outputs":None,"sentiment":None,
        "sentiment_score":None,"latency_ms":int((time.perf_counter()-start)*1000),
        "tokens":None,"mode":"offline_demo","seating_enabled":False,"retained":False,
    }

@app.get("/api/v1/seating/preview",include_in_schema=False)
def seating_preview():
    return preview_page()

@app.post("/api/v1/seating/allocate")
def seating_allocate(request: SeatingRequest):
    try:
        return allocate(request)
    except RuntimeError:
        raise HTTPException(status_code=500,detail="Allocation invariant failed; preview not created.")

@app.api_route("/api/v1/{path:path}",methods=["GET","POST","PUT","PATCH","DELETE"],include_in_schema=False)
def disabled_feature(path: str):
    raise HTTPException(status_code=503,detail="This feature is disabled in the offline conversational demo.")
