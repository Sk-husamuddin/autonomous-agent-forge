import React from 'react';
import { AgentPanelConfig } from './agentConfig';
import { Code, Bug, Flame, HeartPulse } from 'lucide-react';

interface AgentPanelProps {
  config: AgentPanelConfig;
  isRunning: boolean;
  lines: string[];
  waitingCopy: string;
}

const MAX_VISIBLE_LINES = 4;

const ICON_MAP: Record<string, React.ReactNode> = {
  code: <Code className="w-4 h-4" />,
  bug_report: <Bug className="w-4 h-4" />,
  local_fire_department: <Flame className="w-4 h-4" />,
  healing: <HeartPulse className="w-4 h-4" />,
};

export const AgentPanel: React.FC<AgentPanelProps> = ({
  config,
  isRunning,
  lines,
  waitingCopy
}) => {
  const visibleLines = lines.slice(-MAX_VISIBLE_LINES);

  return (
    <div
      className={`bg-slate-900/80 backdrop-blur-sm border border-slate-800 rounded-xl overflow-hidden flex flex-col border-t-2 ${config.accentBorder} ${
        isRunning ? config.glow : ""
      } relative shadow-md transition-all`}
    >
      {config.dangerTint && isRunning && (
        <div className="absolute inset-0 bg-rose-500/5 pointer-events-none" />
      )}

      <div className="p-3.5 border-b border-slate-800 flex justify-between items-center bg-slate-950/40">
        <div className="flex items-center gap-2">
          <span className={`${config.accentText}`}>
            {ICON_MAP[config.icon] || <Code className="w-4 h-4" />}
          </span>
          <h3 className="font-semibold text-xs tracking-wide text-slate-200 uppercase">{config.title}</h3>
        </div>
        <div className="flex items-center gap-1.5">
          <div
            className={`w-2 h-2 rounded-full ${
              isRunning ? `${config.accentDot}` : "bg-slate-600"
            }`}
          />
          <span
            className={`text-xs font-mono font-medium ${
              isRunning ? config.accentText : "text-slate-500"
            }`}
          >
            {isRunning ? "Running" : "Idle"}
          </span>
        </div>
      </div>

      <div
        className={`p-3.5 bg-slate-950/70 flex-1 font-mono text-xs ${
          isRunning ? "text-slate-200" : "text-slate-400 opacity-80"
        }`}
      >
        {visibleLines.length === 0 && (
          <div className="flex">
            <span className="text-slate-600 mr-3 w-4 text-right">1</span>
            <span className="text-slate-500">&gt; {waitingCopy}</span>
          </div>
        )}
        {visibleLines.map((line, i) => (
          <div className="flex mb-1" key={i}>
            <span className="text-slate-600 mr-3 w-4 text-right">{i + 1}</span>
            <span className={config.dangerTint ? `${config.accentText}` : "text-slate-300"}>
              &gt; {line}
            </span>
          </div>
        ))}
        {isRunning && visibleLines.length > 0 && (
          <div className="flex">
            <span className="text-slate-600 mr-3 w-4 text-right">
              {visibleLines.length + 1}
            </span>
            <span className={`animate-pulse ${config.dangerTint ? config.accentText : "text-slate-300"}`}>
              _
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
