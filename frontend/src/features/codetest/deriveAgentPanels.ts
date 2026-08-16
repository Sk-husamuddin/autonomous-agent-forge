import { LogEntry, SwarmStatus } from '../../types/codetest';
import { AgentPanelConfig } from './agentConfig';

const WAITING_COPY: Record<string, string> = {
  coder: "Waiting for task assignment...",
  tester: "Waiting for code update...",
  red_team: "No security scan in progress...",
  patcher: "No vulnerabilities detected yet",
};

export function deriveAgentPanels(logs: LogEntry[], panelConfigs: AgentPanelConfig[], swarmStatus: SwarmStatus) {
  const lastLog = logs[logs.length - 1];

  return panelConfigs.map((config) => {
    const agentKeys = config.matches ?? [config.key];
    const lines = logs
      .filter((entry) => agentKeys.includes(entry.agent))
      .map((entry) => entry.detail || entry.action);

    const isRunning =
      swarmStatus === "running" && !!lastLog && agentKeys.includes(lastLog.agent);

    return {
      config,
      lines,
      isRunning,
      waitingCopy: WAITING_COPY[config.key] ?? "Idle",
    };
  });
}
