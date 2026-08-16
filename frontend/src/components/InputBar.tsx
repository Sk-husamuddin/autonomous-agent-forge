import React, { useState, useRef, useEffect } from 'react';
import { Send, Sparkles, AlertCircle, ArrowUp } from 'lucide-react';

interface InputBarProps {
  onSubmit: (idea: string) => void;
  isLoading: boolean;
}

const SAMPLE_IDEAS = [
  'AI tool for freelancers to auto-generate invoices & track payment deadlines',
  'B2B marketplace connecting sustainable packaging suppliers with DTC brands',
  'Autonomous AI financial analyst for SMB inventory & cash flow forecasting',
  'Personalized AI tutor for medical students with automated flashcards',
];

export const InputBar: React.FC<InputBarProps> = ({ onSubmit, isLoading }) => {
  const [idea, setIdea] = useState('');
  const [validationError, setValidationError] = useState<string | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (isLoading) return;

    const trimmed = idea.trim();
    if (trimmed.length < 10) {
      setValidationError('Please enter at least 10 characters describing your startup idea.');
      return;
    }

    setValidationError(null);
    onSubmit(trimmed);
    setIdea('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSelectSample = (sample: string) => {
    setIdea(sample);
    setValidationError(null);
    if (textareaRef.current) {
      textareaRef.current.focus();
    }
  };

  const isTooShort = idea.trim().length > 0 && idea.trim().length < 10;

  return (
    <div className="fixed bottom-0 left-0 right-0 lg:left-72 z-30 p-4 md:p-6 bg-gradient-to-t from-[#121614] via-[#121614]/90 to-transparent pointer-events-none">
      <div className="max-w-4xl mx-auto pointer-events-auto space-y-3">
        {/* Validation error notice */}
        {validationError && (
          <div className="p-2.5 bg-amber-950/90 border border-amber-800/80 rounded-xl text-amber-200 text-xs flex items-center gap-2 shadow-lg animate-shake">
            <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
            <span>{validationError}</span>
          </div>
        )}

        {/* Input Container */}
        <form 
          onSubmit={handleSubmit}
          className="glass-panel-glow rounded-2xl p-2 md:p-3 border border-emerald-500/30 flex items-end gap-2 shadow-2xl transition-all focus-within:border-emerald-500/60"
        >
          <div className="flex-1 min-w-0 pl-2">
            <textarea
              ref={textareaRef}
              rows={2}
              value={idea}
              onChange={(e) => {
                setIdea(e.target.value);
                if (validationError) setValidationError(null);
              }}
              onKeyDown={handleKeyDown}
              disabled={isLoading}
              placeholder="Describe a startup idea to research (e.g. AI tool that helps freelancers auto-generate invoices)..."
              className="w-full bg-transparent border-0 text-stone-100 placeholder-stone-500 text-sm md:text-base focus:outline-none focus:ring-0 resize-none py-1 scrollbar-none"
            />

            <div className="flex items-center justify-between text-[11px] text-stone-500 pt-1 border-t border-stone-800/40">
              <span className="flex items-center gap-1">
                <Sparkles className="w-3 h-3 text-emerald-500/80" />
                Press <kbd className="px-1 py-0.5 bg-stone-800 rounded border border-stone-700 text-stone-300">Enter</kbd> to submit
              </span>

              <span className={`font-mono ${isTooShort ? 'text-amber-400 font-semibold' : 'text-stone-500'}`}>
                {idea.trim().length}/10 chars min
              </span>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading || idea.trim().length === 0}
            className={`
              p-3.5 rounded-xl font-semibold text-white shadow-lg flex items-center justify-center shrink-0 transition-all duration-200
              ${isLoading || idea.trim().length === 0
                ? 'bg-stone-800 text-stone-500 cursor-not-allowed border border-stone-700/50'
                : 'bg-emerald-600 hover:bg-emerald-500 text-white shadow-emerald-950/50 hover:scale-105 active:scale-95'
              }
            `}
            title="Start Autonomous Market Research"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>

        {/* Preset Sample Ideas */}
        {!isLoading && idea.length === 0 && (
          <div className="hidden sm:flex flex-wrap items-center justify-center gap-2 pt-1">
            <span className="text-[11px] font-medium text-stone-500">Try researching:</span>
            {SAMPLE_IDEAS.map((sample, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => handleSelectSample(sample)}
                className="text-[11px] text-stone-300 hover:text-emerald-300 bg-stone-900/80 hover:bg-stone-800/90 border border-stone-800 hover:border-emerald-800/50 px-2.5 py-1 rounded-full transition-all truncate max-w-xs"
              >
                {sample}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
