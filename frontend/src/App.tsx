import React, { useState, useEffect } from 'react';
import { Header, AppMode } from './components/shell/Header';
import { Sidebar, PastSession } from './components/shell/Sidebar';
import { SettingsModal } from './components/shell/SettingsModal';
import { AgentStatusBlock } from './components/common/AgentStatusBlock';
import { InputBar } from './components/InputBar';
import { ResultsSection } from './components/ResultsSection';
import { CodetestDashboard } from './features/codetest/CodetestDashboard';
import { researchApi, codetestApi, getApiBaseUrl } from './services/api';
import { ResearchJobStatus } from './types/research';
import { RunSummary } from './types/codetest';
import { Sparkles, Bot, AlertCircle } from 'lucide-react';

export function App() {
  const [mode, setMode] = useState<AppMode>('research');
  const [apiBaseUrl, setApiBaseUrl] = useState<string>(getApiBaseUrl());
  const [isBackendHealthy, setIsBackendHealthy] = useState<boolean | null>(null);
  const [isCheckingHealth, setIsCheckingHealth] = useState<boolean>(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState<boolean>(false);
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState<boolean>(false);

  // Research Agent State
  const [sessions, setSessions] = useState<PastSession[]>(() => {
    const saved = localStorage.getItem('RESEARCH_SESSIONS');
    return saved ? JSON.parse(saved) : [];
  });
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [currentJob, setCurrentJob] = useState<ResearchJobStatus | null>(null);
  const [currentIdea, setCurrentIdea] = useState<string>('');
  const [isSubmittingResearch, setIsSubmittingResearch] = useState<boolean>(false);
  const [researchError, setResearchError] = useState<string | null>(null);

  // Swarm / Code Testing Agent State
  const [swarmRuns, setSwarmRuns] = useState<RunSummary[]>([]);
  const [activeRunId, setActiveRunId] = useState<string | null>(null);

  // Save research sessions to localStorage
  useEffect(() => {
    localStorage.setItem('RESEARCH_SESSIONS', JSON.stringify(sessions));
  }, [sessions]);

  // Check health on mount and when apiBaseUrl changes
  useEffect(() => {
    checkHealth();
  }, [apiBaseUrl]);

  // Load swarm runs list when switching to codetest mode or on mount
  useEffect(() => {
    loadSwarmRuns();
  }, [mode]);

  // Poll research job status
  useEffect(() => {
    if (!currentJob?.job_id || currentJob.status === 'completed' || currentJob.status === 'failed') {
      return;
    }

    const interval = setInterval(async () => {
      try {
        const updated = await researchApi.getJobStatus(currentJob.job_id);
        setCurrentJob(updated);
      } catch (err) {
        console.error('Failed to poll research job status:', err);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [currentJob?.job_id, currentJob?.status]);

  const checkHealth = async () => {
    setIsCheckingHealth(true);
    try {
      await researchApi.checkHealth();
      setIsBackendHealthy(true);
    } catch {
      setIsBackendHealthy(false);
    } finally {
      setIsCheckingHealth(false);
    }
  };

  const loadSwarmRuns = async () => {
    try {
      const res = await codetestApi.listRuns();
      setSwarmRuns(res.runs || []);
      if (res.runs && res.runs.length > 0 && !activeRunId) {
        setActiveRunId(res.runs[0].run_id);
      }
    } catch (err) {
      console.error('Failed to load swarm runs:', err);
    }
  };

  const handleStartResearch = async (idea: string) => {
    setIsSubmittingResearch(true);
    setResearchError(null);
    setCurrentIdea(idea);

    try {
      const res = await researchApi.startJob(idea);
      const newJob: ResearchJobStatus = {
        job_id: res.job_id,
        status: 'pending',
        current_node: 'starting',
      };
      setCurrentJob(newJob);

      const newSession: PastSession = {
        id: res.job_id,
        idea,
        timestamp: Date.now(),
      };
      setSessions((prev) => [newSession, ...prev]);
      setActiveSessionId(res.job_id);
    } catch (err: any) {
      setResearchError(err.message || 'Failed to start research job');
      setCurrentJob(null);
    } finally {
      setIsSubmittingResearch(false);
    }
  };

  const handleSelectSession = (session: PastSession) => {
    setActiveSessionId(session.id);
    setCurrentIdea(session.idea);
    setCurrentJob({
      job_id: session.id,
      status: 'completed',
      current_node: 'completed',
    });
    // Attempt fetching full state
    researchApi.getJobStatus(session.id).then(setCurrentJob).catch(() => {});
  };

  const handleDeleteSession = (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setSessions((prev) => prev.filter((s) => s.id !== id));
    if (activeSessionId === id) {
      setActiveSessionId(null);
      setCurrentJob(null);
    }
  };

  const handleSaveApiBaseUrl = (newUrl: string) => {
    localStorage.setItem('API_BASE_URL', newUrl);
    setApiBaseUrl(newUrl);
  };

  return (
    <div className="bg-[#0b0f19] text-slate-100 min-h-screen flex flex-col font-sans selection:bg-indigo-500/30 selection:text-indigo-200">
      {/* Persistent Shell Header */}
      <Header
        mode={mode}
        onSelectMode={(newMode) => setMode(newMode)}
        apiBaseUrl={apiBaseUrl}
        isBackendHealthy={isBackendHealthy}
        onOpenSettings={() => setIsSettingsOpen(true)}
        onOpenMobileSidebar={() => setIsMobileSidebarOpen(true)}
        onCheckHealth={checkHealth}
        isCheckingHealth={isCheckingHealth}
      />

      {/* Persistent Shell Sidebar */}
      <Sidebar
        mode={mode}
        sessions={sessions}
        activeSessionId={activeSessionId}
        onSelectSession={handleSelectSession}
        onNewAction={() => {
          if (mode === 'research') {
            setActiveSessionId(null);
            setCurrentJob(null);
            setCurrentIdea('');
          } else {
            // New swarm run
            setActiveRunId(null);
          }
        }}
        onDeleteSession={handleDeleteSession}
        isOpenMobile={isMobileSidebarOpen}
        onCloseMobile={() => setIsMobileSidebarOpen(false)}
        apiBaseUrl={apiBaseUrl}
        onOpenSettings={() => setIsSettingsOpen(true)}
        swarmRuns={swarmRuns}
        activeRunId={activeRunId}
        onSelectRun={(runId) => setActiveRunId(runId)}
      />

      {/* Main Mode View Area */}
      <div className="lg:pl-72 flex-1 flex flex-col min-h-screen">
        {mode === 'research' ? (
          <main className="flex-1 flex flex-col pt-20 pb-36 px-4 lg:px-8 max-w-5xl mx-auto w-full">
            {/* Header Hero Title */}
            {!currentJob && (
              <div className="text-center py-12 md:py-16 space-y-4">
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>LangGraph Autonomous Research Network</span>
                </div>
                <h1 className="text-3xl md:text-5xl font-bold tracking-tight text-slate-100">
                  Autonomous Market Intelligence
                </h1>
                <p className="text-sm md:text-base text-slate-400 max-w-2xl mx-auto leading-relaxed">
                  Enter a startup concept to dispatch autonomous AI agents. Our multi-agent graph plans search strategies, scrapes market data, computes financial benchmarks, analyzes customer sentiment, and outputs a downloadable report.
                </p>
              </div>
            )}

            {/* Research Error Notice */}
            {researchError && (
              <div className="p-4 bg-rose-950/80 border border-rose-800 rounded-2xl text-rose-200 text-sm flex items-start gap-3 my-4">
                <AlertCircle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
                <div>
                  <span className="font-semibold block">Failed to initialize research job</span>
                  <span>{researchError}</span>
                </div>
              </div>
            )}

            {/* Active Workflow Status */}
            {currentJob && (
              <AgentStatusBlock
                currentNode={currentJob.current_node}
                status={currentJob.status}
                error={currentJob.error}
              />
            )}

            {/* Research Results / PDF Report Section */}
            {currentJob && (
              <ResultsSection
                jobStatus={currentJob}
                startupIdea={currentIdea}
              />
            )}

            {/* Input Bar pinned to bottom */}
            <InputBar
              onSubmit={handleStartResearch}
              isLoading={isSubmittingResearch || (currentJob?.status === 'running' || currentJob?.status === 'pending')}
            />
          </main>
        ) : (
          <CodetestDashboard
            activeRunId={activeRunId}
            onSelectRun={(runId) => setActiveRunId(runId)}
            onRunCreated={(runId) => {
              setActiveRunId(runId);
              loadSwarmRuns();
            }}
          />
        )}
      </div>

      {/* Settings Modal */}
      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        apiBaseUrl={apiBaseUrl}
        onSaveApiBaseUrl={handleSaveApiBaseUrl}
        isHealthy={isBackendHealthy}
        onTestHealth={checkHealth}
        isChecking={isCheckingHealth}
      />
    </div>
  );
}

export default App;
