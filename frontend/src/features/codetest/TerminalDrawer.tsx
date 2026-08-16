import React, { useEffect, useRef, useState } from 'react';
import { LogEntry, AgentName } from '../../types/codetest';
import { ChevronDown, ChevronUp, Terminal } from 'lucide-react';

interface TerminalDrawerProps {
  logs: LogEntry[];
}

const AGENT_COLOR: Record<AgentName, string> = {
  coder: "text-indigo-400",
  tester: "text-emerald-400",
  red_team_static: "text-rose-400",
  red_team_llm: "text-rose-400",
  patcher: "text-amber-400",
  orchestrator: "text-slate-400",
};

function formatTime(timestamp: string): string {
  try {
    return new Date(timestamp).toLocaleTimeString("en-GB", { hour12: false });
  } catch {
    return timestamp;
  }
}

export const TerminalDrawer: React.FC<TerminalDrawerProps> = ({ logs }) => {
  const [open, setOpen] = useState(true);
  const scrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (open && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs, open]);

  return (
    <div
      className={`fixed bottom-0 left-0 lg:left-72 right-0 bg-slate-950/95 backdrop-blur-md border-t border-slate-800 z-30 flex flex-col transition-all duration-300 ${
        open ? "h-40" : "h-7"
      }`}
    >
      <button
        onClick={() => setOpen((o) => !o)}
        className="h-7 flex items-center justify-between px-4 border-b border-slate-800 bg-slate-900/90 cursor-pointer w-full text-slate-300 hover:text-slate-100"
      >
        <span className="text-xs font-mono font-semibold uppercase tracking-wider flex items-center gap-2">
          <Terminal className="w-3.5 h-3.5 text-indigo-400" />
          Swarm Live Log Stream ({logs.length} events)
        </span>
        {open ? <ChevronDown className="w-4 h-4 text-slate-400" /> : <ChevronUp className="w-4 h-4 text-slate-400" />}
      </button>

      {open && (
        <div
          ref={scrollRef}
          className="flex-1 p-3 overflow-y-auto font-mono text-xs text-slate-300 space-y-1 bg-slate-950"
        >
          {logs.length === 0 && (
            <div className="text-slate-500 font-mono">Waiting for swarm execution logs...</div>
          )}
          {logs.map((entry, i) => (
            <div key={`${entry.timestamp}-${i}`} className="leading-relaxed">
              <span className="text-slate-600 mr-2">[{formatTime(entry.timestamp)}]</span>
              <span className={AGENT_COLOR[entry.agent] ?? "text-slate-300"}>
                {entry.agent !== "orchestrator" && `[${entry.agent}] `}
                {entry.action}
                {entry.detail ? ` — ${entry.detail}` : ""}
              </span>
            </div>
          ))}
          <div>
            <span className="animate-pulse text-indigo-400 font-bold">_</span>
          </div>
        </div>
      )}
    </div>
  );
};
