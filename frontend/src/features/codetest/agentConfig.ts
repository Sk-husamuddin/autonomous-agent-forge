export interface AgentPanelConfig {
  key: string;
  matches?: string[];
  title: string;
  icon: string;
  accentBorder: string;
  accentText: string;
  accentDot: string;
  glow: string;
  dangerTint?: boolean;
}

export const AGENT_PANELS: AgentPanelConfig[] = [
  {
    key: "coder",
    title: "Coder Agent",
    icon: "code",
    accentBorder: "border-t-indigo-500",
    accentText: "text-indigo-400",
    accentDot: "bg-indigo-400",
    glow: "shadow-indigo-500/20 shadow-lg",
  },
  {
    key: "tester",
    title: "Tester Agent",
    icon: "bug_report",
    accentBorder: "border-t-emerald-500",
    accentText: "text-emerald-400",
    accentDot: "bg-emerald-400",
    glow: "shadow-emerald-500/20 shadow-lg",
  },
  {
    key: "red_team",
    matches: ["red_team_static", "red_team_llm"],
    title: "Red-Team Agent",
    icon: "local_fire_department",
    accentBorder: "border-t-rose-500",
    accentText: "text-rose-400",
    accentDot: "bg-rose-500 animate-pulse",
    glow: "shadow-rose-500/20 shadow-lg",
    dangerTint: true,
  },
  {
    key: "patcher",
    title: "Patcher Agent",
    icon: "healing",
    accentBorder: "border-t-amber-500",
    accentText: "text-amber-400",
    accentDot: "bg-amber-400",
    glow: "shadow-amber-500/20 shadow-lg",
  },
];
