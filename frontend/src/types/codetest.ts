export type Language = "python" | "javascript";
export type Severity = "low" | "medium" | "high" | "critical";
export type StaticTool = "bandit" | "semgrep" | "npm_audit";
export type AgentName = "coder" | "tester" | "red_team_static" | "red_team_llm" | "patcher" | "orchestrator";
export type SwarmStatus = "running" | "done" | "flagged_for_human_review";

export interface TaskSpec {
  description: string;
  language: Language;
}

export interface CodeState {
  current: string;
  history: string[];
}

export interface TestResults {
  passed: boolean;
  failures: string[];
  output: string;
}

export interface StaticFinding {
  tool: StaticTool;
  severity: Severity;
  description: string;
  location: string;
  resolved: boolean;
}

export interface LLMFinding {
  vulnerability_class: string;
  severity: Severity;
  description: string;
  location: string;
  resolved: boolean;
}

export interface Vulnerabilities {
  static_findings: StaticFinding[];
  llm_findings: LLMFinding[];
}

export interface PatchEntry {
  vulnerability_addressed: string;
  diff: string;
  explanation: string;
  timestamp: string;
}

export interface LogEntry {
  timestamp: string;
  agent: AgentName;
  action: string;
  detail: string;
}

export interface SwarmState {
  task: TaskSpec;
  code: CodeState;
  test: TestResults | null;
  vulnerabilities: Vulnerabilities;
  patch_history: PatchEntry[];
  iteration: number;
  max_iterations: number;
  status: SwarmStatus;
  logs: LogEntry[];
  run_id: string;
}

export interface RunSummary {
  run_id: string;
  status: SwarmStatus;
  description: string;
  language: Language;
  iteration: number;
  created?: string | null;
}

export function createInitialSwarmState(task?: TaskSpec): SwarmState {
  return {
    task: task ?? { description: "", language: "python" },
    code: { current: "", history: [] },
    test: null,
    vulnerabilities: { static_findings: [], llm_findings: [] },
    patch_history: [],
    iteration: 0,
    max_iterations: 5,
    status: "running",
    logs: [],
    run_id: "",
  };
}

export function applyStatePatch(state: SwarmState, patch: Partial<SwarmState>): SwarmState {
  const merged = { ...state };
  for (const key of Object.keys(patch) as (keyof SwarmState)[]) {
    const incoming = patch[key];
    const existing = state[key];
    if (
      incoming &&
      typeof incoming === "object" &&
      !Array.isArray(incoming) &&
      existing &&
      typeof existing === "object" &&
      !Array.isArray(existing)
    ) {
      (merged as any)[key] = { ...(existing as any), ...(incoming as any) };
    } else {
      (merged as any)[key] = incoming;
    }
  }
  return merged;
}
