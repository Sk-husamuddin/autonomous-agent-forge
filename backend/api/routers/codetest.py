import os
import json
import uuid
import asyncio
from typing import Dict, Optional, List
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks

from src.swarm.state import SwarmState, Task, CodeState, LogEntry
from api.schemas.codetest import RunRequest, RunResponse
from config import get_settings

router = APIRouter(tags=["Code Testing Swarm"])

# In-memory run storage
runs: Dict[str, SwarmState] = {}
# WebSocket connections per run
ws_connections: Dict[str, List[WebSocket]] = {}

# Persistence directory
PERSIST_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "runs"))
os.makedirs(PERSIST_DIR, exist_ok=True)

# Captured event loop for broadcasting from background threads
main_loop: Optional[asyncio.AbstractEventLoop] = None


def set_main_loop(loop: asyncio.AbstractEventLoop):
    global main_loop
    main_loop = loop


def persist_run(state: SwarmState) -> None:
    """Persist run state to JSON file."""
    filepath = os.path.join(PERSIST_DIR, f"{state.run_id}.json")
    with open(filepath, "w") as f:
        f.write(state.model_dump_json(indent=2))


def load_run(run_id: str) -> Optional[SwarmState]:
    """Load run state from JSON file."""
    filepath = os.path.join(PERSIST_DIR, f"{run_id}.json")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            data = json.load(f)
        return SwarmState(**data)
    return None


async def broadcast_log(run_id: str, log: LogEntry):
    """Broadcast log entry to all WebSocket connections for this run."""
    if run_id in ws_connections:
        message = {
            "type": "log",
            "run_id": run_id,
            "log": json.loads(log.model_dump_json()),
        }
        disconnected = []
        for ws in ws_connections[run_id]:
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            if ws in ws_connections[run_id]:
                ws_connections[run_id].remove(ws)


async def broadcast_state(run_id: str, state: SwarmState):
    """Broadcast state update to all WebSocket connections for this run."""
    if run_id in ws_connections:
        message = {
            "type": "state",
            "run_id": run_id,
            "state": json.loads(state.model_dump_json()),
        }
        disconnected = []
        for ws in ws_connections[run_id]:
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            if ws in ws_connections[run_id]:
                ws_connections[run_id].remove(ws)


def run_swarm_sync(run_id: str, task_description: str, language: str, max_iterations: int, api_key: str):
    """Run the swarm synchronously (for background task)."""
    if api_key:
        os.environ["OPENROUTER_API_KEY"] = api_key

    initial_state = SwarmState(
        task=Task(description=task_description, language=language),
        code=CodeState(current=""),
        max_iterations=max_iterations,
        run_id=run_id,
    )

    runs[run_id] = initial_state
    persist_run(initial_state)

    def on_step(state: SwarmState):
        state.run_id = run_id
        runs[run_id] = state
        persist_run(state)
        if main_loop and main_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_state(run_id, state), main_loop)
            if state.logs:
                asyncio.run_coroutine_threadsafe(broadcast_log(run_id, state.logs[-1]), main_loop)

    from src.swarm.graph import run_phase4

    try:
        run_phase4(
            task_description=task_description,
            language=language,
            max_iterations=max_iterations,
            on_step_callback=on_step,
        )
    except Exception as e:
        current_state = runs.get(run_id) or initial_state
        current_state.status = "flagged_for_human_review"
        current_state.add_log("orchestrator", "error", f"Swarm run failed with error: {str(e)}")
        on_step(current_state)


@router.post("/run", response_model=RunResponse)
async def start_run(request: RunRequest, background_tasks: BackgroundTasks):
    """Start a new swarm run."""
    run_id = str(uuid.uuid4())
    settings = get_settings()

    api_key = os.getenv("OPENROUTER_API_KEY") or settings.OPENROUTER_API_KEY
    if not api_key:
        if os.getenv("MOCK_LLM", settings.MOCK_LLM).lower() == "true":
            api_key = "mock_key"
        else:
            raise HTTPException(status_code=500, detail="OPENROUTER_API_KEY not configured")

    background_tasks.add_task(
        run_swarm_sync, run_id, request.description, request.language, request.max_iterations, api_key
    )

    return RunResponse(run_id=run_id, status="running")


@router.get("/run/{run_id}", response_model=SwarmState)
async def get_run(run_id: str):
    """Get run state by ID."""
    if run_id in runs:
        return runs[run_id]

    state = load_run(run_id)
    if state:
        runs[run_id] = state
        return state

    raise HTTPException(status_code=404, detail="Run not found")


@router.websocket("/run/{run_id}/stream")
async def stream_run(websocket: WebSocket, run_id: str):
    """Stream live state updates via WebSocket."""
    await websocket.accept()

    if run_id not in ws_connections:
        ws_connections[run_id] = []
    ws_connections[run_id].append(websocket)

    try:
        last_sent_json = None
        state = runs.get(run_id) or load_run(run_id)
        if state:
            last_sent_json = state.model_dump_json()
            await websocket.send_json({
                "type": "state",
                "run_id": run_id,
                "state": json.loads(last_sent_json),
            })
            if state.status != "running":
                await websocket.close(code=1000)
                return

        while True:
            await asyncio.sleep(0.5)
            current_state = runs.get(run_id) or load_run(run_id)
            if current_state:
                current_json = current_state.model_dump_json()
                if current_json != last_sent_json:
                    last_sent_json = current_json
                    await websocket.send_json({
                        "type": "state",
                        "run_id": run_id,
                        "state": json.loads(current_json),
                    })
                if current_state.status != "running":
                    await websocket.close(code=1000)
                    break

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        if run_id in ws_connections and websocket in ws_connections[run_id]:
            ws_connections[run_id].remove(websocket)
        if run_id in ws_connections and not ws_connections[run_id]:
            del ws_connections[run_id]


@router.get("/runs")
async def list_runs():
    """List all runs."""
    run_list = []
    seen = set()

    for run_id, state in runs.items():
        seen.add(run_id)
        run_list.append({
            "run_id": run_id,
            "status": state.status,
            "description": state.task.description,
            "language": state.task.language,
            "iteration": state.iteration,
            "created": state.logs[0].timestamp.isoformat() if state.logs else None,
        })

    if os.path.exists(PERSIST_DIR):
        for filename in os.listdir(PERSIST_DIR):
            if filename.endswith(".json"):
                rid = filename[:-5]
                if rid not in seen:
                    state = load_run(rid)
                    if state:
                        seen.add(rid)
                        run_list.append({
                            "run_id": rid,
                            "status": state.status,
                            "description": state.task.description,
                            "language": state.task.language,
                            "iteration": state.iteration,
                            "created": state.logs[0].timestamp.isoformat() if state.logs else None,
                        })

    return {"runs": run_list}
