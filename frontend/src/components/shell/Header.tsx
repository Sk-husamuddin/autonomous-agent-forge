import React from 'react';
import { 
  Menu, 
  Sliders, 
  RefreshCw,
  Search,
  ShieldAlert,
  Sparkles,
  Bot
} from 'lucide-react';

export type AppMode = 'research' | 'codetest';

interface HeaderProps {
  mode: AppMode;
  onSelectMode: (mode: AppMode) => void;
  apiBaseUrl: string;
  isBackendHealthy: boolean | null;
  onOpenSettings: () => void;
  onOpenMobileSidebar: () => void;
  onCheckHealth: () => void;
  isCheckingHealth: boolean;
}

export const Header: React.FC<HeaderProps> = ({
  mode,
  onSelectMode,
  apiBaseUrl,
  isBackendHealthy,
  onOpenSettings,
  onOpenMobileSidebar,
  onCheckHealth,
  isCheckingHealth
}) => {
  return (
    <header className="fixed top-0 left-0 right-0 lg:left-72 z-30 h-16 bg-[#0f172a]/90 backdrop-blur-md border-b border-slate-800/80 px-4 lg:px-8 flex items-center justify-between transition-all duration-300">
      <div className="flex items-center gap-3">
        <button
          onClick={onOpenMobileSidebar}
          className="lg:hidden p-2 text-slate-400 hover:text-slate-100 rounded-lg hover:bg-slate-800"
          aria-label="Open sidebar"
        >
          <Menu className="w-5 h-5" />
        </button>

        {/* Mode Switcher Tabs */}
        <div className="flex items-center bg-slate-900/90 border border-slate-800 p-1 rounded-xl gap-1">
          <button
            onClick={() => onSelectMode('research')}
            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              mode === 'research'
                ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 shadow-sm'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
            }`}
          >
            <Search className="w-3.5 h-3.5" />
            <span>Research Agent</span>
          </button>

          <button
            onClick={() => onSelectMode('codetest')}
            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              mode === 'codetest'
                ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 shadow-sm'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
            }`}
          >
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>Code Testing Agent</span>
          </button>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* Backend Health Connection Indicator */}
        <div 
          onClick={onCheckHealth}
          className="flex items-center gap-2 bg-slate-900/90 border border-slate-800 hover:border-slate-700 px-3 py-1.5 rounded-xl text-xs cursor-pointer group transition-all"
          title={`Click to recheck health of ${apiBaseUrl}`}
        >
          <div className="relative flex items-center justify-center">
            {isBackendHealthy === true ? (
              <>
                <span className="w-2 h-2 rounded-full bg-emerald-500" />
                <span className="absolute w-2 h-2 rounded-full bg-emerald-400 animate-ping opacity-75" />
              </>
            ) : isBackendHealthy === false ? (
              <span className="w-2 h-2 rounded-full bg-rose-500" />
            ) : (
              <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse" />
            )}
          </div>

          <div className="flex items-center gap-1.5 text-slate-300 font-medium">
            <span className="hidden md:inline">API:</span>
            {isBackendHealthy === true ? (
              <span className="text-emerald-400">Connected (8000)</span>
            ) : isBackendHealthy === false ? (
              <span className="text-rose-400">Disconnected</span>
            ) : (
              <span className="text-amber-400">Checking...</span>
            )}
          </div>

          <RefreshCw className={`w-3 h-3 text-slate-500 group-hover:text-slate-300 transition-transform ${isCheckingHealth ? 'animate-spin' : ''}`} />
        </div>

        {/* Settings Button */}
        <button
          onClick={onOpenSettings}
          className="p-2 text-slate-400 hover:text-slate-100 bg-slate-900/80 border border-slate-800 hover:border-slate-700 rounded-xl transition-all"
          title="API Keys & Endpoint Settings"
        >
          <Sliders className="w-4 h-4" />
        </button>
      </div>
    </header>
  );
};
