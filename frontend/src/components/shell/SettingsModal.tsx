import React, { useState } from 'react';
import { 
  X, 
  CheckCircle2, 
  AlertCircle, 
  RefreshCw, 
  Server, 
  Sliders,
  Key
} from 'lucide-react';

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  apiBaseUrl: string;
  onSaveApiBaseUrl: (newUrl: string) => void;
  isHealthy: boolean | null;
  onTestHealth: () => void;
  isChecking: boolean;
}

export const SettingsModal: React.FC<SettingsModalProps> = ({
  isOpen,
  onClose,
  apiBaseUrl,
  onSaveApiBaseUrl,
  isHealthy,
  onTestHealth,
  isChecking
}) => {
  const [inputUrl, setInputUrl] = useState(apiBaseUrl);

  if (!isOpen) return null;

  const handleSave = () => {
    let formatted = inputUrl.trim();
    if (formatted.endsWith('/')) {
      formatted = formatted.slice(0, -1);
    }
    onSaveApiBaseUrl(formatted);
    onClose();
  };

  const PRESETS = [
    { label: 'Unified FastAPI (Port 8000)', url: 'http://localhost:8000' },
    { label: 'Legacy Research API (Port 8001)', url: 'http://localhost:8001' },
    { label: 'Relative /api Proxy', url: '/api' },
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-md animate-fadeIn">
      <div className="w-full max-w-lg bg-slate-900 border border-slate-700/80 rounded-2xl p-6 space-y-6 shadow-2xl relative">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-indigo-950 border border-indigo-800/60 flex items-center justify-center text-indigo-400">
              <Sliders className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-semibold text-lg text-slate-100">
                Agent Suite Integration Settings
              </h3>
              <p className="text-xs text-slate-400">Configure single unified API base URL endpoint</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-slate-200 rounded-lg hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* API Base Input */}
        <div className="space-y-3">
          <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider">
            Unified API Base URL
          </label>
          <div className="relative">
            <Server className="w-4 h-4 absolute left-3 top-3 text-slate-500" />
            <input
              type="text"
              value={inputUrl}
              onChange={(e) => setInputUrl(e.target.value)}
              placeholder="e.g. http://localhost:8000"
              className="w-full bg-slate-950 border border-slate-700 rounded-xl pl-9 pr-24 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
            />
            <button
              onClick={onTestHealth}
              disabled={isChecking}
              className="absolute right-2 top-1.5 px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-medium flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3 h-3 ${isChecking ? 'animate-spin' : ''}`} />
              <span>Test Health</span>
            </button>
          </div>

          {/* Preset Buttons */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-xs text-slate-400">Quick Presets:</span>
            {PRESETS.map((p) => (
              <button
                key={p.url}
                type="button"
                onClick={() => setInputUrl(p.url)}
                className={`text-xs px-2.5 py-1 rounded-lg border transition-all ${
                  inputUrl === p.url
                    ? 'bg-indigo-950/80 border-indigo-500/60 text-indigo-300'
                    : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200'
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
        </div>

        {/* Health Diagnostic Box */}
        <div className="p-4 rounded-xl bg-slate-950/90 border border-slate-800 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-400 font-medium">Endpoint Connection Status:</span>
            {isHealthy === true ? (
              <span className="flex items-center gap-1.5 text-emerald-400 font-semibold">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Connected & Healthy</span>
              </span>
            ) : isHealthy === false ? (
              <span className="flex items-center gap-1.5 text-rose-400 font-semibold">
                <AlertCircle className="w-4 h-4 text-rose-400" />
                <span>Unreachable / Offline</span>
              </span>
            ) : (
              <span className="text-amber-400 font-medium">Not Tested Yet</span>
            )}
          </div>

          <p className="text-[11px] text-slate-400 leading-relaxed">
            Targeting <code className="text-indigo-300 bg-slate-900 px-1 py-0.5 rounded">{inputUrl}/api/health</code>. Both Research Agent (<code className="text-slate-300">/api/research</code>) and DevSecOps Swarm Agent (<code className="text-slate-300">/api/codetest</code>) are served over this unified endpoint.
          </p>
        </div>

        {/* Info Box on Environment Variables */}
        <div className="p-4 rounded-xl bg-indigo-950/30 border border-indigo-800/40 space-y-1.5">
          <div className="flex items-center gap-2 text-xs font-semibold text-indigo-300">
            <Key className="w-4 h-4" />
            <span>Backend Environment Config</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            LLM API keys (<code className="text-indigo-300">GITHUB_MODELS_TOKEN</code>, <code className="text-indigo-300">GROQ_API_KEY</code>, <code className="text-indigo-300">TAVILY_API_KEY</code>) are securely managed on the backend in <code className="text-slate-300">backend/.env</code>.
          </p>
        </div>

        {/* Actions */}
        <div className="flex items-center justify-end gap-3 pt-2 border-t border-slate-800">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-semibold text-slate-400 hover:text-slate-200"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold rounded-xl shadow-lg shadow-indigo-950/40 transition-all"
          >
            Save Settings
          </button>
        </div>
      </div>
    </div>
  );
};
