import React, { useState } from 'react';
import { 
  Plus, 
  Sparkles, 
  Clock, 
  Trash2, 
  ChevronDown, 
  ChevronRight, 
  FileText, 
  Search,
  Bot,
  Sliders,
  X,
  ShieldCheck,
  Code
} from 'lucide-react';
import { AppMode } from './Header';
import { RunSummary } from '../../types/codetest';

export interface PastSession {
  id: string;
  idea: string;
  timestamp: number;
}

interface SidebarProps {
  mode: AppMode;
  sessions: PastSession[];
  activeSessionId: string | null;
  onSelectSession: (session: PastSession) => void;
  onNewAction: () => void;
  onDeleteSession: (id: string, e: React.MouseEvent) => void;
  isOpenMobile: boolean;
  onCloseMobile: () => void;
  apiBaseUrl: string;
  onOpenSettings: () => void;
  swarmRuns?: RunSummary[];
  activeRunId?: string | null;
  onSelectRun?: (runId: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  mode,
  sessions,
  activeSessionId,
  onSelectSession,
  onNewAction,
  onDeleteSession,
  isOpenMobile,
  onCloseMobile,
  apiBaseUrl,
  onOpenSettings,
  swarmRuns = [],
  activeRunId,
  onSelectRun,
}) => {
  const [searchQuery, setSearchQuery] = useState('');

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpenMobile && (
        <div 
          className="fixed inset-0 bg-black/70 backdrop-blur-xs z-40 lg:hidden"
          onClick={onCloseMobile}
        />
      )}

      <aside className={`
        fixed top-0 left-0 bottom-0 z-50 w-72 bg-[#0f172a] border-r border-slate-800/80 flex flex-col transition-transform duration-300 ease-in-out
        ${isOpenMobile ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
      `}>
        {/* Header Branding */}
        <div className="p-4 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className={`w-9 h-9 rounded-xl flex items-center justify-center shadow-lg border ${
              mode === 'research'
                ? 'bg-gradient-to-br from-emerald-500 to-teal-700 shadow-emerald-950/40 border-emerald-400/30'
                : 'bg-gradient-to-br from-indigo-500 to-violet-700 shadow-indigo-950/40 border-indigo-400/30'
            }`}>
              <Bot className="w-5 h-5 text-slate-950" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-base text-slate-100 tracking-wide">InnoGenesis</span>
                <span className="text-[10px] font-semibold tracking-wider text-emerald-400 bg-emerald-950/80 border border-emerald-800/50 px-1.5 py-0.5 rounded">v2026</span>
              </div>
              <p className="text-xs text-slate-400">
                {mode === 'research' ? 'Market Research Suite' : 'DevSecOps Swarm'}
              </p>
            </div>
          </div>

          <button 
            onClick={onCloseMobile}
            className="lg:hidden p-1.5 text-slate-400 hover:text-slate-200 rounded-lg hover:bg-slate-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Action Button */}
        <div className="p-4">
          <button
            onClick={() => {
              onNewAction();
              onCloseMobile();
            }}
            className={`w-full flex items-center justify-center gap-2 font-medium py-3 px-4 rounded-xl shadow-md transition-all duration-200 group active:scale-[0.98] text-white ${
              mode === 'research'
                ? 'bg-emerald-600 hover:bg-emerald-500 shadow-emerald-950/30'
                : 'bg-indigo-600 hover:bg-indigo-500 shadow-indigo-950/30'
            }`}
          >
            <Plus className="w-5 h-5 transition-transform group-hover:rotate-90" />
            <span>{mode === 'research' ? 'New Research' : 'Start Swarm Run'}</span>
            <Sparkles className="w-4 h-4 opacity-80 ml-auto" />
          </button>
        </div>

        {/* Search Input */}
        <div className="px-4 pb-2">
          <div className="relative">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-500" />
            <input
              type="text"
              placeholder={mode === 'research' ? 'Search research...' : 'Search runs...'}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-slate-900/80 border border-slate-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/30"
            />
          </div>
        </div>

        {/* Dynamic Sessions / Runs List */}
        <div className="flex-1 overflow-y-auto px-3 py-2 space-y-4">
          {mode === 'research' ? (
            <div className="space-y-1">
              <div className="px-2 py-1 text-[11px] font-semibold tracking-wider text-slate-400 uppercase flex items-center gap-1.5">
                <Clock className="w-3 h-3 text-slate-500" />
                Research Sessions ({sessions.length})
              </div>
              {sessions
                .filter(s => s.idea.toLowerCase().includes(searchQuery.toLowerCase()))
                .map((session) => {
                  const isActive = session.id === activeSessionId;
                  return (
                    <div
                      key={session.id}
                      onClick={() => {
                        onSelectSession(session);
                        onCloseMobile();
                      }}
                      className={`
                        group relative flex items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs transition-all border
                        ${isActive 
                          ? 'bg-emerald-950/50 border-emerald-600/50 text-emerald-200 shadow-sm' 
                          : 'bg-slate-900/40 border-transparent text-slate-300 hover:bg-slate-800/60 hover:text-slate-100 hover:border-slate-800'
                        }
                      `}
                    >
                      <div className="flex items-start gap-2.5 min-w-0 pr-6">
                        <FileText className={`w-4 h-4 shrink-0 mt-0.5 ${isActive ? 'text-emerald-400' : 'text-slate-500 group-hover:text-slate-400'}`} />
                        <span className="truncate font-normal leading-tight">
                          {session.idea}
                        </span>
                      </div>

                      <button
                        onClick={(e) => onDeleteSession(session.id, e)}
                        title="Delete research session"
                        className="absolute right-2 opacity-0 group-hover:opacity-100 p-1 text-slate-500 hover:text-rose-400 rounded transition-opacity"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  );
                })}
              {sessions.length === 0 && (
                <div className="text-center py-6 px-3 border border-dashed border-slate-800 rounded-xl my-2">
                  <Sparkles className="w-6 h-6 text-slate-600 mx-auto mb-1.5 opacity-60" />
                  <p className="text-xs text-slate-400 font-medium">No research jobs yet</p>
                </div>
              )}
            </div>
          ) : (
            <div className="space-y-1">
              <div className="px-2 py-1 text-[11px] font-semibold tracking-wider text-slate-400 uppercase flex items-center gap-1.5">
                <ShieldCheck className="w-3 h-3 text-slate-500" />
                Swarm Runs ({swarmRuns.length})
              </div>
              {swarmRuns
                .filter(r => r.description.toLowerCase().includes(searchQuery.toLowerCase()))
                .map((run) => {
                  const isActive = run.run_id === activeRunId;
                  return (
                    <div
                      key={run.run_id}
                      onClick={() => {
                        onSelectRun?.(run.run_id);
                        onCloseMobile();
                      }}
                      className={`
                        group relative flex items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs transition-all border
                        ${isActive 
                          ? 'bg-indigo-950/50 border-indigo-600/50 text-indigo-200 shadow-sm' 
                          : 'bg-slate-900/40 border-transparent text-slate-300 hover:bg-slate-800/60 hover:text-slate-100 hover:border-slate-800'
                        }
                      `}
                    >
                      <div className="flex items-start gap-2.5 min-w-0">
                        <Code className={`w-4 h-4 shrink-0 mt-0.5 ${isActive ? 'text-indigo-400' : 'text-slate-500 group-hover:text-slate-400'}`} />
                        <div className="truncate min-w-0">
                          <p className="truncate font-normal leading-tight">{run.description}</p>
                          <span className="text-[10px] text-slate-500">{run.language} • Iteration {run.iteration}</span>
                        </div>
                      </div>
                    </div>
                  );
                })}
              {swarmRuns.length === 0 && (
                <div className="text-center py-6 px-3 border border-dashed border-slate-800 rounded-xl my-2">
                  <ShieldCheck className="w-6 h-6 text-slate-600 mx-auto mb-1.5 opacity-60" />
                  <p className="text-xs text-slate-400 font-medium">No swarm runs yet</p>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer Workspace Status */}
        <div className="p-3 border-t border-slate-800/80 bg-slate-950/40 flex items-center justify-between text-xs">
          <div className="flex items-center gap-2 min-w-0">
            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-slate-400 truncate text-[11px]">
              FastAPI Unified Server (Port 8000)
            </span>
          </div>

          <button
            onClick={onOpenSettings}
            title="Configure Integration Settings"
            className="p-1.5 text-slate-400 hover:text-indigo-400 hover:bg-slate-800 rounded-lg transition-colors"
          >
            <Sliders className="w-4 h-4" />
          </button>
        </div>
      </aside>
    </>
  );
};
