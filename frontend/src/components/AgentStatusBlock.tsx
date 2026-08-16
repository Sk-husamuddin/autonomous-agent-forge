import React from 'react';
import { 
  CheckCircle2, 
  Loader2, 
  AlertCircle, 
  Search, 
  Globe, 
  BarChart3, 
  MessageSquareHeart, 
  FileCheck,
  Bot
} from 'lucide-react';
import { JobStatus } from '../types';

interface AgentStatusBlockProps {
  currentNode: string | null;
  status: JobStatus;
  error?: string | null;
}

interface NodeStep {
  id: string;
  label: string;
  description: string;
  icon: React.ReactNode;
}

const NODES: NodeStep[] = [
  {
    id: 'planner_node',
    label: 'Planning research queries',
    description: 'Deconstructing startup concept into domain search vectors',
    icon: <Search className="w-4 h-4" />,
  },
  {
    id: 'scrape_agent',
    label: 'Scraping the web for market data',
    description: 'Aggregating market size, industry statistics, and competitor data',
    icon: <Globe className="w-4 h-4" />,
  },
  {
    id: 'analyze_agent',
    label: 'Analyzing competitors & market size',
    description: 'Evaluating TAM/SAM/SOM financial models & key market players',
    icon: <BarChart3 className="w-4 h-4" />,
  },
  {
    id: 'synthesize_agent',
    label: 'Synthesizing customer sentiment',
    description: 'Mining pain points, positive adoption signals & buyer intent',
    icon: <MessageSquareHeart className="w-4 h-4" />,
  },
  {
    id: 'report_writer_agent',
    label: 'Writing the final report & generating PDF',
    description: 'Synthesizing executive summary, strategic roadmap & PDF artifact',
    icon: <FileCheck className="w-4 h-4" />,
  },
];

export const AgentStatusBlock: React.FC<AgentStatusBlockProps> = ({
  currentNode,
  status,
  error
}) => {
  // Find node index
  const getCurrentIndex = () => {
    if (status === 'completed') return NODES.length;
    if (!currentNode) return 0;
    const idx = NODES.findIndex(n => n.id === currentNode);
    return idx >= 0 ? idx : 0;
  };

  const currentIndex = getCurrentIndex();

  return (
    <div className="w-full glass-panel-glow rounded-2xl p-5 md:p-6 my-6 border border-emerald-500/30 transition-all">
      <div className="flex items-center justify-between pb-4 mb-4 border-b border-stone-800/80">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-emerald-950 border border-emerald-500/40 flex items-center justify-center text-emerald-400">
            <Bot className="w-4 h-4 animate-bounce" />
          </div>
          <div>
            <h3 className="font-heading font-semibold text-stone-100 text-sm md:text-base flex items-center gap-2">
              Autonomous Agent Workflow
            </h3>
            <p className="text-xs text-stone-400">
              {status === 'running' || status === 'pending'
                ? 'Multi-agent network executing research pipeline...'
                : status === 'completed'
                ? 'All nodes completed successfully'
                : 'Execution halted with error'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {status === 'running' || status === 'pending' ? (
            <span className="flex items-center gap-2 text-xs font-medium text-emerald-400 bg-emerald-950/80 border border-emerald-800/50 px-3 py-1 rounded-full">
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
              <span>Processing Step {Math.min(currentIndex + 1, NODES.length)}/5</span>
            </span>
          ) : status === 'completed' ? (
            <span className="flex items-center gap-1.5 text-xs font-semibold text-emerald-300 bg-emerald-900/40 border border-emerald-600/40 px-3 py-1 rounded-full">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span>Pipeline Complete</span>
            </span>
          ) : (
            <span className="flex items-center gap-1.5 text-xs font-semibold text-rose-300 bg-rose-950/80 border border-rose-800/50 px-3 py-1 rounded-full">
              <AlertCircle className="w-3.5 h-3.5 text-rose-400" />
              <span>Execution Failed</span>
            </span>
          )}
        </div>
      </div>

      {/* Checklist Steps */}
      <div className="space-y-3 relative">
        {NODES.map((node, idx) => {
          const isDone = status === 'completed' || idx < currentIndex;
          const isActive = (status === 'running' || status === 'pending') && idx === currentIndex;
          const isPending = idx > currentIndex && status !== 'completed';
          const isFailed = status === 'failed' && idx === currentIndex;

          return (
            <div 
              key={node.id}
              className={`
                flex items-start gap-3.5 p-3 rounded-xl border transition-all duration-300
                ${isActive 
                  ? 'bg-emerald-950/50 border-emerald-500/50 shadow-md shadow-emerald-950/30' 
                  : isDone 
                  ? 'bg-stone-900/40 border-stone-800/60 opacity-90' 
                  : isFailed
                  ? 'bg-rose-950/40 border-rose-800/60 text-rose-200'
                  : 'bg-stone-900/20 border-stone-900/40 opacity-50'
                }
              `}
            >
              <div className="mt-0.5 shrink-0">
                {isDone ? (
                  <div className="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 flex items-center justify-center">
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  </div>
                ) : isActive ? (
                  <div className="w-6 h-6 rounded-full bg-emerald-500 text-stone-950 flex items-center justify-center shadow-lg shadow-emerald-500/30">
                    <Loader2 className="w-4 h-4 animate-spin" />
                  </div>
                ) : isFailed ? (
                  <div className="w-6 h-6 rounded-full bg-rose-500/20 text-rose-400 border border-rose-500/40 flex items-center justify-center">
                    <AlertCircle className="w-4 h-4 text-rose-400" />
                  </div>
                ) : (
                  <div className="w-6 h-6 rounded-full bg-stone-800 text-stone-500 border border-stone-700/50 flex items-center justify-center text-xs font-semibold">
                    {idx + 1}
                  </div>
                )}
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4 className={`text-xs md:text-sm font-semibold flex items-center gap-2 ${
                    isActive ? 'text-emerald-300' : isDone ? 'text-stone-200' : 'text-stone-400'
                  }`}>
                    <span className={isActive ? 'text-emerald-400' : 'text-stone-500'}>
                      {node.icon}
                    </span>
                    <span>{node.label}</span>
                  </h4>

                  {isActive && (
                    <span className="text-[11px] font-mono text-emerald-400/80 animate-pulse">
                      Running node...
                    </span>
                  )}
                </div>
                <p className="text-[11px] md:text-xs text-stone-400 mt-0.5">
                  {node.description}
                </p>
              </div>
            </div>
          );
        })}
      </div>

      {error && (
        <div className="mt-4 p-3 bg-rose-950/80 border border-rose-800/80 rounded-xl text-rose-200 text-xs flex items-start gap-2">
          <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold block">Execution Error:</span>
            <span>{error}</span>
          </div>
        </div>
      )}
    </div>
  );
};
