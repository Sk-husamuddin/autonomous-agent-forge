from pydantic import BaseModel
from src.swarm.state import (
    SwarmState,
    Task,
    CodeState,
    LogEntry,
    Vulnerabilities,
    StaticFinding,
    LLMFinding,
    PatchEntry,
    TestResults,
)


class RunRequest(BaseModel):
    description: str
    language: str = "python"
    max_iterations: int = 5


class RunResponse(BaseModel):
    run_id: str
    status: str


__all__ = [
    "RunRequest",
    "RunResponse",
    "SwarmState",
    "Task",
    "CodeState",
    "LogEntry",
    "Vulnerabilities",
    "StaticFinding",
    "LLMFinding",
    "PatchEntry",
    "TestResults",
]
