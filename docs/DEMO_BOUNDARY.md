# Evidence and safe demo boundary

Repo tree comparison against JSR2406/AI-CHATBOT- main found 51 identical file blobs out of 52 files under the exam repo's backend/app, frontend/src and api source paths. Repository README describes general RAG/voice/sentiment, and no room/student/seat allocation entities or domain files exist. The exam-specific project name alone is not evidence of an implemented seating system. Preserve distinction: generic wrapper prototype, not a separate working seating product. No invented allocation data, real student records or provider calls.

## Implemented preview
- Standalone FastAPI app with public liveness, truthful capability note, and bounded stateless text demo. The response is a fixed capability notice, not AI inference or seating advice; no user input/IDs echoed, database storage, embeddings, tools, uploads, voice, sentiment, session history or feedback. Legacy data/provider routes unmounted and explicitly 503; serverless import-failure fallback generic 503 without internal traceback, absolute paths, env flags or configuration.
- Input maximum 1,000 characters, 8 KiB declared and streamed body cap, five-second body deadline, fixed per-process 30/min request quota, no-store and no credentialed wildcard CORS. Generic input errors do not echo rejected records. No user identity is needed for the public demo because no user state or private data is exposed; the legacy backend is not safe for public use.
- UI labels offline and hides upload/feedback/voice/analytics/settings controls from the preview; no browser key or model/network inference. Local browser message state is ephemeral; never type private student data.
- Minimal serverless/demo image dependencies and nonroot container; historical RAG and chatbot modules remain in repo for separate review, not mounted. Historical deployed URLs and full UI build unverified.

## Verification
`python -m pytest tests/test_offline_demo.py -q` six offline synthetic tests: root/health mode, deterministic no-echo stateless chat including fake tool/session requests, disabled legacy data/provider endpoints, input validation, declared+chunked body limits/deadline/rate, generic diagnostic failure. No actual student records, documents, provider, external network or deployment.

A true seating application would require an explicitly scoped room/seat model, pseudonymous student IDs, session/exam/capacity/constraint rules, deterministic allocator with unassigned/conflict reporting, audit/review and tenant permissions. That is not implemented or represented as working in this draft.


**Follow-up:** a separate stacked draft now contains a provisional private synthetic seating vertical slice. The duplication finding remains about the original source. See SEATING_PREVIEW.md; the generic chat stays unchanged and does not allocate seats.
