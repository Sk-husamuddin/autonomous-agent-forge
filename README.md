# InnoGenesis 2026 — Unified Agent Suite

A production-grade, unified full-stack web application combining two agentic AI systems:
1. **Autonomous Market Research Agent** (LangGraph multi-agent research synthesis)
2. **DevSecOps Swarm / Code Testing Agent** (Coder, Tester, Red-Team & Patcher agents)

Both agents run in **one single FastAPI backend process** and **one React 19 + TypeScript + Tailwind CSS v4 frontend**, allowing seamless mode switching from a unified app shell.

```
┌─────────────────────────────────────────────────────────────┐
│    InnoGenesis Unified React 19 Frontend (Port 3000)        │
│   [ Mode: Research Agent ]   [ Mode: Code Testing Agent ]   │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / REST & WebSockets
┌──────────────────────────────▼──────────────────────────────┐
│       Single FastAPI Backend Process (Port 8000)            │
│   /api/research/*                  /api/codetest/*          │
│   • LangGraph Research Graph       • LangGraph Swarm Graph  │
│   • MongoDB Job Persistence        • File State & WebSocket │
└─────────────────────────────────────────────────────────────┘
```

---

## Workspace Layout

```
complete-innogenesis/
├── backend/                       # Unified FastAPI application (Port 8000)
│   ├── app.py                     # Primary FastAPI entrypoint
│   ├── config.py                  # Single Pydantic settings loading all env vars
│   ├── requirements.txt           # Unified backend Python dependencies
│   ├── api/
│   │   ├── routers/
│   │   │   ├── research.py        # Mounted at /api/research
│   │   │   ├── codetest.py        # Mounted at /api/codetest (REST + WebSockets)
│   │   │   └── health.py          # Health check endpoint
│   │   └── schemas/               # API request/response schemas
│   ├── agent/                     # Market Research agent nodes & LangGraph workflow
│   ├── src/swarm/                 # DevSecOps Swarm agent nodes & LangGraph workflow
│   ├── db/                        # MongoDB client & index initialization
│   ├── reports/                   # Generated PDF market reports
│   ├── runs/                      # Swarm run persistence JSON files
│   └── tests/                     # 61 passing unit & integration tests
├── frontend/                      # Unified React 19 + TypeScript + Tailwind v4 App
│   ├── package.json               # Frontend dependencies & scripts
│   ├── vite.config.ts             # Vite configuration
│   ├── src/
│   │   ├── App.tsx                # Client-side router & Mode switcher shell
│   │   ├── services/
│   │   │   ├── api.ts             # Namespaced researchApi & codetestApi clients
│   │   │   └── useSwarmSocket.ts  # WebSocket streaming hook
│   │   ├── components/
│   │   │   ├── shell/             # Header, Sidebar, ModeSwitcher, SettingsModal
│   │   │   └── common/            # AgentStatusBlock
│   │   └── features/
│   │       ├── research/          # Research Agent UI views & PDF export
│   │       └── codetest/          # DevSecOps Swarm UI (AgentPanel, DiffViewer, VulnerabilityList, TerminalDrawer)
├── IMPLEMENTATION_PLAN.md         # Phased implementation plan & skill audit
└── README.md                      # Unified application documentation
```

---

## Required Environment Variables (`backend/.env`)

Create a `.env` file in `backend/.env` with the following variables:

```env
# Server
HOST=0.0.0.0
PORT=8000
ALLOWED_ORIGINS=*

# Project A — Research Agent Configuration
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=innogenisi_research
GITHUB_MODELS_TOKEN=your_github_models_token_here
TAVILY_API_KEY=your_tavily_api_key_here

# Unified AI / LLM Provider Key (Shared by Project A & Project B)
OPENROUTER_API_KEY=your_openrouter_api_key_here

# DevSecOps Swarm / Code Testing Agent Configuration
MOCK_LLM=false
```

*Note: If `OPENROUTER_API_KEY` or `GITHUB_MODELS_TOKEN` are not set, you can set `MOCK_LLM=true` to run both agents using intelligent mock generation.*

---

## Running the Application

### 1. Start the Unified Backend (Terminal 1)

```bash
cd backend
python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at **http://localhost:8000** with interactive docs at **http://localhost:8000/docs**.

### 2. Start the Unified Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Open your browser to **http://localhost:3000** (or the URL printed by Vite).

---

## Running Test Suites

### Backend Unit & Integration Tests

```bash
cd backend
pytest -v
```

*Includes unit tests covering OpenRouter client integration, Swarm LLM retry/fallback, test suite convergence, research nodes, MongoDB serialization, and unified REST / WebSocket endpoints.*

### Frontend Type Check & Production Build

```bash
cd frontend
npm run lint
npm run build
```

---

## Key Features & Endpoints

- **Research Agent**:
  - `POST /api/research/research` — Start a market research report job.
  - `GET /api/research/research/{job_id}` — Poll research status, chart data, and report download URL.
- **Code Testing Agent**:
  - **OpenRouter LLM Integration**: Powered by OpenRouter (`meta-llama/llama-3.3-70b-instruct` primary, `meta-llama/llama-3.1-8b-instruct` fallback) with Anthropic & Mock fallback.
  - **Test Suite Convergence**: Test suites are generated once on the initial iteration and reused across retry attempts for deterministic code convergence.
  - **Resilient WebSockets & REST Fallback**: Real-time streaming via `WS /api/codetest/run/{run_id}/stream` featuring exponential backoff auto-reconnects, automatic REST polling fallback (`GET /api/codetest/run/{run_id}`), and manual UI reconnect controls.
  - `POST /api/codetest/run` — Trigger a DevSecOps swarm code generation & security analysis run.
  - `GET /api/codetest/run/{run_id}` — Fetch run state and vulnerabilities.
  - `GET /api/codetest/runs` — List all current and historical swarm runs.
- **Unified Health**:
  - `GET /api/health` — Unified health status check.
