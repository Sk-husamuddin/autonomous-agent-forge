import React, { useState } from 'react';
import { 
  X, 
  CheckCircle2, 
  AlertCircle, 
  RefreshCw, 
  Globe, 
  Server, 
  Sliders, 
  ExternalLink,
  ShieldAlert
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
    { label: 'Local FastAPI (Port 8001)', url: 'http://localhost:8001' },
    { label: 'Express Proxy / AI Studio Mock', url: '/api' },
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-md animate-fadeIn">
      <div className="w-full max-w-lg glass-panel-glow rounded-2xl border border-stone-700/80 p-6 space-y-6 shadow-2xl relative">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-stone-800">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-emerald-950 border border-emerald-800/60 flex items-center justify-center text-emerald-400">
              <Sliders className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-heading font-semibold text-lg text-stone-100">
                Backend Connection Settings
              </h3>
              <p className="text-xs text-stone-400">Configure Autonomous Market Research Agent API</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 text-stone-400 hover:text-stone-200 rounded-lg hover:bg-stone-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* API Base Input */}
        <div className="space-y-3">
          <label className="block text-xs font-semibold text-stone-300 uppercase tracking-wider">
            API Base URL Endpoint
          </label>
          <div className="relative">
            <Server className="w-4 h-4 absolute left-3 top-3 text-stone-500" />
            <input
              type="text"
              value={inputUrl}
              onChange={(e) => setInputUrl(e.target.value)}
              placeholder="e.g. http://localhost:8001 or /api"
              className="w-full bg-stone-900 border border-stone-700 rounded-xl pl-9 pr-24 py-2.5 text-sm text-stone-100 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500"
            />
            <button
              onClick={onTestHealth}
              disabled={isChecking}
              className="absolute right-2 top-1.5 px-3 py-1 bg-stone-800 hover:bg-stone-700 text-stone-200 border border-stone-700 rounded-lg text-xs font-medium flex items-center gap-1.5"
            >
              <RefreshCw className={`w-3 h-3 ${isChecking ? 'animate-spin' : ''}`} />
              <span>Test Health</span>
            </button>
          </div>

          {/* Preset Buttons */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-xs text-stone-400">Quick Presets:</span>
            {PRESETS.map((p) => (
              <button
                key={p.url}
                type="button"
                onClick={() => setInputUrl(p.url)}
                className={`text-xs px-2.5 py-1 rounded-lg border transition-all ${
                  inputUrl === p.url
                    ? 'bg-emerald-950/80 border-emerald-500/60 text-emerald-300'
                    : 'bg-stone-900 border-stone-800 text-stone-400 hover:text-stone-200'
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
        </div>

        {/* Health Diagnostic Box */}
        <div className="p-4 rounded-xl bg-stone-900/90 border border-stone-800 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-stone-400 font-medium">Endpoint Status:</span>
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

          <p className="text-[11px] text-stone-400 leading-relaxed">
            Targeting <code className="text-emerald-300 bg-stone-950 px-1 py-0.5 rounded">{inputUrl}/health</code>.
            If connecting to a local FastAPI backend running on <code className="text-stone-300">http://localhost:8001</code>, ensure <code className="text-stone-300">uvicorn app:app --port 8001</code> is running. If offline, switch to <code className="text-emerald-300">/api</code> for Express proxy fallback.
          </p>
        </div>

        {/* Actions */}
        <div className="flex items-center justify-end gap-3 pt-2 border-t border-stone-800">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-semibold text-stone-400 hover:text-stone-200"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold rounded-xl shadow-lg shadow-emerald-950/40 transition-all"
          >
            Save Endpoint Config
          </button>
        </div>
      </div>
    </div>
  );
};
