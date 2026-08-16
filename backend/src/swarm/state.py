from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime
import uuid


class Task(BaseModel):
    description: str
    language: Literal["python", "javascript"]


class CodeState(BaseModel):
    current: str
    history: list[str] = Field(default_factory=list)


class TestResults(BaseModel):
    passed: bool
    failures: list[str] = Field(default_factory=list)
    output: str = ""


class StaticFinding(BaseModel):
    tool: Literal["bandit", "semgrep", "npm_audit"]
    severity: Literal["low", "medium", "high", "critical"]
    description: str
    location: str
    resolved: bool = False


class LLMFinding(BaseModel):
    vulnerability_class: str
    severity: Literal["low", "medium", "high", "critical"]
    description: str
    location: str
    resolved: bool = False


class Vulnerabilities(BaseModel):
    static_findings: list[StaticFinding] = Field(default_factory=list)
    llm_findings: list[LLMFinding] = Field(default_factory=list)


class PatchEntry(BaseModel):
    vulnerability_addressed: str
    diff: str
    explanation: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class LogEntry(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    agent: Literal["coder", "tester", "red_team_static", "red_team_llm", "patcher", "orchestrator"]
    action: str
    detail: str


class SwarmState(BaseModel):
    task: Task
    code: CodeState
    test: TestResults | None = None
    test_code: str | None = None
    vulnerabilities: Vulnerabilities = Field(default_factory=Vulnerabilities)
    patch_history: list[PatchEntry] = Field(default_factory=list)
    iteration: int = 0
    max_iterations: int = 5
    status: Literal["running", "done", "flagged_for_human_review"] = "running"
    logs: list[LogEntry] = Field(default_factory=list)
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    def add_log(self, agent: Literal["coder", "tester", "red_team_static", "red_team_llm", "patcher", "orchestrator"], action: str, detail: str) -> None:
        self.logs.append(LogEntry(agent=agent, action=action, detail=detail))