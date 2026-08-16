import React, { useMemo, useState } from 'react';
import { diffLines } from 'diff';
import { Maximize2, Minimize2, GitCommit } from 'lucide-react';

interface DiffViewerProps {
  history: string[];
  current: string;
  filename?: string;
}

export const DiffViewer: React.FC<DiffViewerProps> = ({
  history,
  current,
  filename = "code diff"
}) => {
  const [expanded, setExpanded] = useState(false);
  const previous = history[history.length - 1] ?? "";

  const parts = useMemo(() => diffLines(previous, current), [previous, current]);
  const hasChanges = previous !== current && current !== "";

  return (
    <div className="bg-slate-900/90 backdrop-blur-sm border border-slate-800 rounded-xl overflow-hidden mt-4 shadow-lg">
      <div className="p-3 border-b border-slate-800 bg-slate-950/60 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <GitCommit className="w-4 h-4 text-indigo-400" />
          <span className="font-mono text-xs font-semibold text-slate-200">{filename}</span>
        </div>
        <button 
          onClick={() => setExpanded((e) => !e)} 
          className="p-1 text-slate-400 hover:text-slate-200 rounded hover:bg-slate-800 transition-colors"
          title={expanded ? "Collapse viewer" : "Expand viewer"}
        >
          {expanded ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
        </button>
      </div>

      {!hasChanges ? (
        <div className="flex items-center justify-center h-32 font-mono text-xs text-slate-500">
          No diff yet — waiting on Coder agent's first code version.
        </div>
      ) : (
        <div
          className={`flex flex-col md:flex-row bg-slate-950/90 font-mono text-xs overflow-hidden ${
            expanded ? "h-[32rem]" : "h-64"
          }`}
        >
          <div className="flex-1 border-r border-slate-800 p-2.5 overflow-y-auto">
            <div className="text-[10px] text-slate-500 font-bold mb-1 uppercase tracking-wider">Before (Previous Iteration)</div>
            {parts
              .filter((p) => !p.added)
              .flatMap((p, pi) =>
                p.value
                  .split("\n")
                  .filter((line, i, arr) => !(i === arr.length - 1 && line === ""))
                  .map((line, li) => (
                    <div
                      key={`${pi}-${li}`}
                      className={`flex px-2 py-0.5 mt-0.5 rounded ${
                        p.removed
                          ? "bg-rose-950/50 text-rose-300 border-l-2 border-rose-500"
                          : "text-slate-400"
                      }`}
                    >
                      <span className="w-6 opacity-50 select-none">{p.removed ? "-" : " "}</span>
                      <span className="whitespace-pre-wrap break-all">{line}</span>
                    </div>
                  ))
              )}
          </div>
          <div className="flex-1 p-2.5 overflow-y-auto">
            <div className="text-[10px] text-slate-500 font-bold mb-1 uppercase tracking-wider">After (Current Code / Patch)</div>
            {parts
              .filter((p) => !p.removed)
              .flatMap((p, pi) =>
                p.value
                  .split("\n")
                  .filter((line, i, arr) => !(i === arr.length - 1 && line === ""))
                  .map((line, li) => (
                    <div
                      key={`${pi}-${li}`}
                      className={`flex px-2 py-0.5 mt-0.5 rounded ${
                        p.added
                          ? "bg-emerald-950/50 text-emerald-300 border-l-2 border-emerald-500"
                          : "text-slate-400"
                      }`}
                    >
                      <span className="w-6 opacity-50 select-none">{p.added ? "+" : " "}</span>
                      <span className="whitespace-pre-wrap break-all">{line}</span>
                    </div>
                  ))
              )}
          </div>
        </div>
      )}
    </div>
  );
};
