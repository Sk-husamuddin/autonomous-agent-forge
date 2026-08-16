import React from 'react';
import { 
  Menu, 
  Sliders, 
  Activity, 
  Bot, 
  ExternalLink,
  ShieldCheck,
  RefreshCw
} from 'lucide-react';

interface HeaderProps {
  apiBaseUrl: string;
  isBackendHealthy: boolean | null;
  onOpenSettings: () => void;
  onOpenMobileSidebar: () => void;
  onCheckHealth: () => void;
  isCheckingHealth: boolean;
}

export const Header: React.FC<HeaderProps> = ({
  apiBaseUrl,
  isBackendHealthy,
  onOpenSettings,
  onOpenMobileSidebar,
  onCheckHealth,
  isCheckingHealth
}) => {
  return (
    <header className="fixed top-0 left-0 right-0 lg:left-72 z-30 h-16 bg-[#121614]/85 backdrop-blur-md border-b border-stone-800/80 px-4 lg:px-8 flex items-center justify-between transition-all duration-300">
      <div className="flex items-center gap-3">
        <button
          onClick={onOpenMobileSidebar}
          className="lg:hidden p-2 text-stone-400 hover:text-stone-100 rounded-lg hover:bg-stone-800"
          aria-label="Open sidebar"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-2.5">
          <h1 className="font-heading font-semibold text-stone-100 text-lg tracking-tight flex items-center gap-2">
            AI Market Research Lab
          </h1>
          <span className="hidden sm:inline-block text-xs font-mono text-emerald-400/90 bg-emerald-950/60 border border-emerald-800/50 px-2 py-0.5 rounded-full">
            Autonomous Agent
          </span>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* Backend Health Connection Indicator */}
        <div 
          onClick={onCheckHealth}
          className="flex items-center gap-2 bg-stone-900/90 border border-stone-800 hover:border-stone-700 px-3 py-1.5 rounded-xl text-xs cursor-pointer group transition-all"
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

          <div className="flex items-center gap-1.5 text-stone-300 font-medium">
            <span className="hidden md:inline">Backend:</span>
            {isBackendHealthy === true ? (
              <span className="text-emerald-400">Healthy</span>
            ) : isBackendHealthy === false ? (
              <span className="text-rose-400">Disconnected</span>
            ) : (
              <span className="text-amber-400">Checking...</span>
            )}
          </div>

          <RefreshCw className={`w-3 h-3 text-stone-500 group-hover:text-stone-300 transition-transform ${isCheckingHealth ? 'animate-spin' : ''}`} />
        </div>

        {/* Settings Button */}
        <button
          onClick={onOpenSettings}
          className="p-2 text-stone-400 hover:text-stone-100 bg-stone-900/80 border border-stone-800 hover:border-stone-700 rounded-xl transition-all"
          title="Backend Integration & API Settings"
        >
          <Sliders className="w-4 h-4" />
        </button>
      </div>
    </header>
  );
};
