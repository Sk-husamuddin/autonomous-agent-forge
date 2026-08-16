import React, { useState } from 'react';
import { TaskSpec, Language } from '../../types/codetest';
import { ShieldCheck, X, Sparkles } from 'lucide-react';

interface StartRunModalProps {
  isOpen: boolean;
  onClose: () => void;
  onStart: (task: TaskSpec & { max_iterations?: number }) => void;
  starting: boolean;
  error?: string | null;
}

export const StartRunModal: React.FC<StartRunModalProps> = ({
  isOpen,
  onClose,
  onStart,
  starting,
  error
}) => {
  const [description, setDescription] = useState(
    "Build a secure login API endpoint with JWT authentication and input validation"
  );
  const [language, setLanguage] = useState<Language>("python");
  const [maxIterations, setMaxIterations] = useState<number>(5);

  if (!isOpen) return null;

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!description.trim()) return;
    onStart({ description: description.trim(), language, max_iterations: maxIterations });
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-md animate-fadeIn">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-lg bg-slate-900 border border-slate-700/80 rounded-2xl shadow-2xl p-6 flex flex-col gap-4 relative"
      >
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-indigo-950 border border-indigo-800/60 flex items-center justify-center text-indigo-400">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h2 className="font-semibold text-lg text-slate-100">
                DevSecOps Swarm Run
              </h2>
              <p className="text-xs text-slate-400">Configure task & language specification</p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-slate-200 rounded-lg hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <p className="text-xs text-slate-400 leading-relaxed">
          The swarm agent pipeline will run autonomously: <strong className="text-indigo-300">Coder</strong> writes the code, <strong className="text-emerald-300">Tester</strong> executes unit tests in a sandbox, <strong className="text-rose-300">Red-Team</strong> performs static & dynamic LLM security scans, and <strong className="text-amber-300">Patcher</strong> hardens vulnerabilities.
        </p>

        <label className="flex flex-col gap-1.5">
          <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
            Task Description
          </span>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={3}
            className="text-sm bg-slate-950 border border-slate-700 rounded-xl p-3 text-slate-100 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
            placeholder="Describe the module or function you want written & tested..."
          />
        </label>

        <div className="grid grid-cols-2 gap-3">
          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider">Language</span>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value as Language)}
              className="text-sm bg-slate-950 border border-slate-700 rounded-xl p-2.5 text-slate-100 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
            >
              <option value="python">Python</option>
              <option value="javascript">JavaScript</option>
            </select>
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider">Max Iterations</span>
            <select
              value={maxIterations}
              onChange={(e) => setMaxIterations(Number(e.target.value))}
              className="text-sm bg-slate-950 border border-slate-700 rounded-xl p-2.5 text-slate-100 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
            >
              <option value={3}>3 Iterations</option>
              <option value={5}>5 Iterations</option>
              <option value={10}>10 Iterations</option>
            </select>
          </label>
        </div>

        {error && (
          <p className="text-xs text-rose-400 bg-rose-950/40 border border-rose-800 rounded-xl p-2.5">
            {error}
          </p>
        )}

        <div className="flex items-center justify-end gap-3 pt-2 border-t border-slate-800">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-xs font-semibold text-slate-400 hover:text-slate-200"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={starting}
            className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold rounded-xl shadow-lg shadow-indigo-950/40 transition-all flex items-center gap-2"
          >
            <Sparkles className="w-4 h-4" />
            <span>{starting ? "Starting Swarm Run..." : "Launch Swarm Run"}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
