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
  CheckCircle2,
  X
} from 'lucide-react';
import { PastSession } from '../types';

interface SidebarProps {
  sessions: PastSession[];
  activeSessionId: string | null;
  onSelectSession: (session: PastSession) => void;
  onNewResearch: () => void;
  onDeleteSession: (id: string, e: React.MouseEvent) => void;
  isOpenMobile: boolean;
  onCloseMobile: () => void;
  apiBaseUrl: string;
  onOpenSettings: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  sessions,
  activeSessionId,
  onSelectSession,
  onNewResearch,
  onDeleteSession,
  isOpenMobile,
  onCloseMobile,
  apiBaseUrl,
  onOpenSettings
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [collapsedGroups, setCollapsedGroups] = useState<Record<string, boolean>>({});

  const toggleGroup = (group: string) => {
    setCollapsedGroups(prev => ({ ...prev, [group]: !prev[group] }));
  };

  // Group sessions by time period
  const groupSessions = () => {
    const now = Date.now();
    const ONE_DAY = 24 * 60 * 60 * 1000;

    const filtered = sessions.filter(s => 
      s.idea.toLowerCase().includes(searchQuery.toLowerCase())
    );

    const groups: { [key: string]: PastSession[] } = {
      Today: [],
      Yesterday: [],
      'Previous 7 Days': [],
      Older: [],
    };

    filtered.forEach(session => {
      const diff = now - session.timestamp;
      if (diff < ONE_DAY) {
        groups.Today.push(session);
      } else if (diff < 2 * ONE_DAY) {
        groups.Yesterday.push(session);
      } else if (diff < 7 * ONE_DAY) {
        groups['Previous 7 Days'].push(session);
      } else {
        groups.Older.push(session);
      }
    });

    return groups;
  };

  const grouped = groupSessions();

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
        fixed top-0 left-0 bottom-0 z-50 w-72 bg-[#171b19] border-r border-stone-800/80 flex flex-col transition-transform duration-300 ease-in-out
        ${isOpenMobile ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
      `}>
        {/* Header Branding */}
        <div className="p-4 border-b border-stone-800/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-700 flex items-center justify-center shadow-lg shadow-emerald-950/40 border border-emerald-400/30">
              <Bot className="w-5 h-5 text-stone-950" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-heading font-bold text-lg text-stone-100 tracking-wide">TERRA AI</span>
                <span className="text-[10px] font-semibold tracking-wider text-emerald-400 bg-emerald-950/80 border border-emerald-800/50 px-1.5 py-0.5 rounded">v2.4</span>
              </div>
              <p className="text-xs text-stone-400">Market Research Lab</p>
            </div>
          </div>

          <button 
            onClick={onCloseMobile}
            className="lg:hidden p-1.5 text-stone-400 hover:text-stone-200 rounded-lg hover:bg-stone-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Action Button */}
        <div className="p-4">
          <button
            onClick={() => {
              onNewResearch();
              onCloseMobile();
            }}
            className="w-full flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-500 text-white font-medium py-3 px-4 rounded-xl shadow-md shadow-emerald-950/30 transition-all duration-200 group active:scale-[0.98]"
          >
            <Plus className="w-5 h-5 transition-transform group-hover:rotate-90" />
            <span>New Research</span>
            <Sparkles className="w-4 h-4 text-emerald-200 opacity-80 ml-auto" />
          </button>
        </div>

        {/* Search Input */}
        <div className="px-4 pb-2">
          <div className="relative">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-stone-500" />
            <input
              type="text"
              placeholder="Search research..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-stone-900/80 border border-stone-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-stone-200 placeholder-stone-500 focus:outline-none focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/30"
            />
          </div>
        </div>

        {/* Past Sessions List */}
        <div className="flex-1 overflow-y-auto px-3 py-2 space-y-4">
          {Object.entries(grouped).map(([groupTitle, groupItems]) => {
            if (groupItems.length === 0) return null;
            const isCollapsed = collapsedGroups[groupTitle];

            return (
              <div key={groupTitle} className="space-y-1">
                <button
                  onClick={() => toggleGroup(groupTitle)}
                  className="w-full flex items-center justify-between px-2 py-1 text-[11px] font-semibold tracking-wider text-stone-400 uppercase hover:text-stone-300"
                >
                  <span className="flex items-center gap-1.5">
                    <Clock className="w-3 h-3 text-stone-500" />
                    {groupTitle} ({groupItems.length})
                  </span>
                  {isCollapsed ? <ChevronRight className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                </button>

                {!isCollapsed && (
                  <div className="space-y-1 pt-0.5">
                    {groupItems.map((session) => {
                      const isActive = session.id === activeSessionId;
                      return (
                        <div
                          key={session.id}
                          onClick={() => {
                            onSelectSession(session);
                            onCloseMobile();
                          }}
                          className={`
                            group relative flex items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs transition-all duration-150 border
                            ${isActive 
                              ? 'bg-emerald-950/40 border-emerald-600/40 text-emerald-200 shadow-xs' 
                              : 'bg-stone-900/40 border-transparent text-stone-300 hover:bg-stone-800/60 hover:text-stone-100 hover:border-stone-800'
                            }
                          `}
                        >
                          <div className="flex items-start gap-2.5 min-w-0 pr-6">
                            <FileText className={`w-4 h-4 shrink-0 mt-0.5 ${isActive ? 'text-emerald-400' : 'text-stone-500 group-hover:text-stone-400'}`} />
                            <span className="truncate font-normal leading-tight">
                              {session.idea}
                            </span>
                          </div>

                          <button
                            onClick={(e) => onDeleteSession(session.id, e)}
                            title="Delete research session"
                            className="absolute right-2 opacity-0 group-hover:opacity-100 p-1 text-stone-500 hover:text-rose-400 rounded transition-opacity"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}

          {sessions.length === 0 && (
            <div className="text-center py-8 px-4 border border-dashed border-stone-800/80 rounded-2xl my-4">
              <Sparkles className="w-8 h-8 text-stone-600 mx-auto mb-2 opacity-60" />
              <p className="text-xs text-stone-400 font-medium">No prior research sessions</p>
              <p className="text-[11px] text-stone-600 mt-1">Submit an idea below to generate market intelligence reports.</p>
            </div>
          )}
        </div>

        {/* Footer Workspace Status */}
        <div className="p-3 border-t border-stone-800/80 bg-stone-950/40 flex items-center justify-between text-xs">
          <div className="flex items-center gap-2 min-w-0">
            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-stone-400 truncate text-[11px]" title={apiBaseUrl}>
              {apiBaseUrl.includes('localhost:8001') ? 'FastAPI (Port 8001)' : 'Express Agent Proxy'}
            </span>
          </div>

          <button
            onClick={onOpenSettings}
            title="Configure Backend Connection Settings"
            className="p-1.5 text-stone-400 hover:text-emerald-400 hover:bg-stone-800 rounded-lg transition-colors"
          >
            <Sliders className="w-4 h-4" />
          </button>
        </div>
      </aside>
    </>
  );
};
