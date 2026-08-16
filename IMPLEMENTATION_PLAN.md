# Implementation Plan - Unified Agent Suite (InnoGenesis 2026)

Unified full-stack agentic AI application merging Project A (**Autonomous Market Research Agent**) and Project B (**DevSecOps Swarm / Code Testing Agent**) into a production-grade single codebase with one FastAPI backend server and one React 19 + Tailwind v4 frontend.

## Skills Applied per Phase
- `@test-driven-development`: Automated baseline execution, unit test preservation (55/55 research tests + swarm tests), and new integration tests (`backend/tests/test_unified_app.py`).
- `@langgraph`: Preserved multi-node LangGraph workflows for both market research synthesis and DevSecOps swarm agent iteration graphs.
- `@api-security-best-practices`: Enforced strict CORS, input validation, clean environment setting objects, and safe API key propagation.
- `@react-component-migration` & `@tailwind-v4-migration`: Migrated Project B JS/JSX components to React 19 + TypeScript (`.tsx`), applying prop interfaces derived from Pydantic schemas and modern Tailwind v4 styling.
- `@fastapi-router-mounting`: Built a single FastAPI process hosting `/api/research/*` and `/api/codetest/*` (REST + WebSockets) with unified lifespan and static file serving.

---

## Architectural Decisions & Deviations

1. **Port Allocations**:
   - Backend: Port **8000** (single FastAPI process).
   - Frontend: Port **3000** (or Vite dev server port), connecting seamlessly to `http://localhost:8000`.
2. **Background Task Concurrency Models**:
   - Research Agent uses FastAPI `BackgroundTasks` for long-running report jobs.
   - DevSecOps Swarm uses threaded execution with `asyncio.run_coroutine_threadsafe` for WebSocket state and log streaming.
   - Both models are maintained distinctly to preserve exact runtime concurrency guarantees.
3. **MongoDB Serialization Guardrail**:
   - Preserved strict fix converting GitHub Models API response objects to plain dictionaries prior to MongoDB persistence (`test_no_raw_response_objects_passed_to_mongodb`).

---

## Deliverables & Test Verification Summary

- **Backend Integration**: 61/61 unit and integration tests passing (`pytest -v` in `backend/`).
- **Frontend Build**: 100% clean build (`npm run build` in `frontend/`).
- **Routing**: Client-side seamless switching between **Research Agent** and **Code Testing Agent** in top bar shell UI.
