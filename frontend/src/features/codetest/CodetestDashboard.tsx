import React, { useState } from 'react';
import { SwarmState, TaskSpec } from '../../types/codetest';
import { useSwarmSocket } from '../../services/useSwarmSocket';
import { AGENT_PANELS } from './agentConfig';
import { deriveAgentPanels } from './deriveAgentPanels';
import { AgentPanel } from './AgentPanel';
import { DiffViewer } from './DiffViewer';
import { VulnerabilityList } from './VulnerabilityList';
import { TerminalDrawer } from './TerminalDrawer';
import { StartRunModal } from './StartRunModal';
import { ShieldCheck, Plus, RefreshCw, AlertTriangle, CheckCircle2, Play } from 'lucide-react';
import { codetestApi } from '../../services/api';

interface CodetestDashboardProps {
  activeRunId: string | null;
  onSelectRun: (runId: string) => void;
  onRunCreated: (runId: string) => void;
}

export const CodetestDashboard: React.FC<CodetestDashboardProps> = ({
  activeRunId,
  onSelectRun,
  onRunCreated,
}) => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const { state, connectionStatus, isPolling, reconnect } = useSwarmSocket(activeRunId);

  const panels = deriveAgentPanels(state.logs, AGENT_PANELS, state.status);
  const filename = state.task.language === "python" ? "app.py diff" : "auth.js diff";

  const handleStartRun = async (task: TaskSpec & { max_iterations?: number }) => {
    setStarting(true);
    setError(null);
    try {
      const res = await codetestApi.startRun(task);
      onRunCreated(res.run_id);
      setIsModalOpen(false);
    } catch (err: any) {
      setError(err.message || "Failed to start swarm run");
    } finally {
      setStarting(false);
    }
  };

  const isRunActive = state.status === "running";
  const isDisconnected = connectionStatus === "closed" || connectionStatus === "error";

  return (
    <div className="flex-1 flex flex-col min-h-screen pt-20 pb-44 px-4 lg:px-8">
      {/* Top Banner / Run Info */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-4 md:p-5 mb-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 shadow-xl">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-950 border border-indigo-500/40 flex items-center justify-center text-indigo-400 shrink-0">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="font-semibold text-base text-slate-100">
                {state.task.description || "DevSecOps Swarm Code Testing Agent"}
              </h2>
              <span className="text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800">
                {state.task.language || "python"}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5 flex items-center gap-2 font-mono">
              <span>Run ID: {activeRunId ? activeRunId.slice(0, 8) : "None selected"}</span>
              <span>•</span>
              <span>Iteration {state.iteration}/{state.max_iterations}</span>
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto justify-between md:justify-end flex-wrap">
          {activeRunId && isDisconnected && isRunActive && (
            <div className="flex items-center gap-1.5 text-xs text-amber-400 font-mono animate-pulse bg-amber-950/40 border border-amber-800/60 px-2.5 py-1 rounded-xl">
              <RefreshCw className="w-3.5 h-3.5 animate-spin text-amber-400" />
              <span>Reconnecting… (falling back to polling)</span>
            </div>
          )}

          <div className="flex items-center gap-2 text-xs font-mono">
            <span className="text-slate-500">WS Connection:</span>
            <span className={`px-2.5 py-1 rounded-full border flex items-center gap-1.5 font-semibold ${
              connectionStatus === 'open'
                ? 'bg-emerald-950/80 text-emerald-400 border-emerald-800'
                : connectionStatus === 'connecting'
                ? 'bg-amber-950/80 text-amber-400 border-amber-800'
                : !isRunActive
                ? 'bg-slate-900 text-slate-300 border-slate-700'
                : 'bg-slate-800 text-slate-400 border-slate-700'
            }`}>
              <span className={`w-1.5 h-1.5 rounded-full ${
                connectionStatus === 'open'
                  ? 'bg-emerald-400 animate-pulse'
                  : connectionStatus === 'connecting'
                  ? 'bg-amber-400 animate-pulse'
                  : !isRunActive
                  ? 'bg-slate-400'
                  : 'bg-amber-400'
              }`} />
              {connectionStatus === 'closed' && !isRunActive ? 'complete' : connectionStatus}
            </span>
          </div>

          {activeRunId && isDisconnected && isRunActive && (
            <button
              onClick={reconnect}
              title="Force reconnect WebSocket stream"
              className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-mono text-xs rounded-xl transition-all shadow-sm active:scale-95"
            >
              <RefreshCw className="w-3.5 h-3.5 text-indigo-400" />
              <span>Reconnect</span>
            </button>
          )}

          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-xs rounded-xl shadow-lg shadow-indigo-950/40 transition-all"
          >
            <Play className="w-3.5 h-3.5" />
            <span>New Swarm Run</span>
          </button>
        </div>
      </div>

      {/* Main Swarm Dashboard Grid */}
      {!activeRunId ? (
        <div className="flex-1 flex flex-col items-center justify-center text-center p-12 border-2 border-dashed border-slate-800 rounded-3xl bg-slate-900/30 my-8">
          <ShieldCheck className="w-12 h-12 text-indigo-400 mb-3 opacity-80" />
          <h3 className="font-semibold text-lg text-slate-200">No Swarm Run Active</h3>
          <p className="text-xs text-slate-400 max-w-md mt-1 mb-6 leading-relaxed">
            Trigger a new code generation & security analysis run to see Coder, Tester, Red-Team, and Patcher agents collaborate in real-time.
          </p>
          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-xs rounded-xl shadow-lg shadow-indigo-950/40 transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Start First Swarm Run</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-8 flex flex-col gap-6">
            {/* 4 Agent Panels Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {panels.map(({ config, lines, isRunning, waitingCopy }) => (
                <AgentPanel
                  key={config.key}
                  config={config}
                  isRunning={isRunning}
                  lines={lines}
                  waitingCopy={waitingCopy}
                />
              ))}
            </div>

            {/* Code Diff Viewer */}
            <DiffViewer history={state.code.history} current={state.code.current} filename={filename} />
          </div>

          {/* Vulnerabilities Column */}
          <div className="lg:col-span-4 flex flex-col">
            <VulnerabilityList 
              vulnerabilities={state.vulnerabilities}
              onAssignPatcher={(finding) => console.log('Assign patcher:', finding)} 
            />
          </div>
        </div>
      )}

      {/* Terminal Drawer for Live WebSocket Logs */}
      <TerminalDrawer logs={state.logs} />

      {/* Start Run Modal */}
      <StartRunModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onStart={handleStartRun}
        starting={starting}
        error={error}
      />
    </div>
  );
};
