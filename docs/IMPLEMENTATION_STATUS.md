# Implementation review — EXAM-SEATING-ARRANGEMENT-CHATBOT

Reviewed 2 January 2027. Based on [existing draft #2](https://github.com/JSR2406/EXAM-SEATING-ARRANGEMENT-CHATBOT/pull/2) at `04c013448b8e5bbb67d833aff508b816cdc74847`. This follow-up is a review branch, not a production release.

## Architecture and intended workflow
FastAPI stateless demo and private reviewer gate → deterministic max-flow placement → independent assignment invariants; React frontend generic demo. Legacy chatbot/model/RAG/voice/tool stack remains unmounted.

## Changes in this follow-up
Add PR-only separate backend and frontend checks. Backend uses minimal `requirements-demo.txt` to avoid activating unrelated AI dependencies; test both offline conversational boundary and 729-case brute-force seat allocation suite. Build real locked React client separately.

## Quality-assurance commands and evidence
`python -m pip install -r backend/requirements-demo.txt httpx pytest`, then `python -m pytest tests/test_offline_demo.py tests/test_seating_preview.py -q`; `cd frontend && npm ci --ignore-scripts --no-audit --no-fund && npm run build`. Earlier stacked draft reported 14 tests; frontend build not previously verified.

Do not interpret earlier PR-reported local results as this new branch's test outcome. For this follow-up consult the exact-head GitHub Actions status, or run the commands locally if CI is unavailable. Do not enable provider credentials, use existing production records, or publish while verifying.

## Remaining implementation and release gates
Actual institution constraints, no student data, schedule adjacency/accommodation/invigilation, authentic policy/approval, ownership/durable audit/network load and browser. No AI inference is necessary for deterministic constrained assignment.

No blanket LangChain, LangGraph, RAG, MCP, A2A or LLM insertion is justified by this application's existing deterministic workflow. Introduce a new AI feature only when an explicit requirement, data contract, evaluation and authorization establish its value.

## Rollback
This proposal does not merge to main or mutate deployed resources. Review the commits and CI before accepting. Reject/close this stacked draft to retain the earlier implementation.
