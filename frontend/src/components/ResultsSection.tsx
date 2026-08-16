import React, { useMemo } from 'react';
import { 
  Download, 
  ExternalLink, 
  TrendingUp, 
  PieChart as PieIcon, 
  FileText, 
  Printer
} from 'lucide-react';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer, 
  PieChart, 
  Pie, 
  Cell 
} from 'recharts';
import { marked } from 'marked';
import { ResearchJobStatus } from '../types/research';

interface ResultsSectionProps {
  jobStatus?: ResearchJobStatus | null;
  job?: any;
  startupIdea?: string;
  apiBaseUrl?: string;
}

const formatCurrency = (amount: number) => {
  if (!amount || isNaN(amount)) return '$0';
  if (amount >= 1e9) return `$${(amount / 1e9).toFixed(1)}B`;
  if (amount >= 1e6) return `$${(amount / 1e6).toFixed(0)}M`;
  if (amount >= 1e3) return `$${(amount / 1e3).toFixed(0)}K`;
  return `$${amount}`;
};

const SENTIMENT_COLORS = {
  Positive: '#10b981', // emerald-500
  Neutral: '#f59e0b',  // amber-500
  Negative: '#f43f5e', // rose-500
};

export const ResultsSection: React.FC<ResultsSectionProps> = ({ 
  jobStatus, 
  job,
  startupIdea,
  apiBaseUrl = 'http://localhost:8000' 
}) => {
  const currentJob = jobStatus || job;

  if (!currentJob) return null;

  const chartData = currentJob?.chart_data || null;
  const reportDraft = currentJob?.report_draft || currentJob?.report_markdown || '';

  // Format TAM SAM SOM for BarChart
  const marketSizeData = useMemo(() => {
    if (!chartData?.market_size) return [];
    const { tam = 0, sam = 0, som = 0 } = chartData.market_size;
    return [
      { name: 'TAM (Total)', value: tam, formatted: formatCurrency(tam), fill: '#059669' },
      { name: 'SAM (Serviceable)', value: sam, formatted: formatCurrency(sam), fill: '#10b981' },
      { name: 'SOM (Obtainable)', value: som, formatted: formatCurrency(som), fill: '#34d399' },
    ];
  }, [chartData]);

  // Format Sentiment Data for PieChart
  const sentimentPieData = useMemo(() => {
    const sentimentObj = chartData?.sentiment || chartData?.sentiment_distribution;
    if (!sentimentObj) return [];
    
    if (typeof sentimentObj === 'object' && 'positive' in sentimentObj) {
      return [
        { name: 'Positive', value: sentimentObj.positive || 0, color: SENTIMENT_COLORS.Positive },
        { name: 'Neutral', value: sentimentObj.neutral || 0, color: SENTIMENT_COLORS.Neutral },
        { name: 'Negative', value: sentimentObj.negative || 0, color: SENTIMENT_COLORS.Negative },
      ];
    }

    return Object.entries(sentimentObj).map(([key, val]) => ({
      name: key,
      value: Number(val) || 0,
      color: SENTIMENT_COLORS[key as keyof typeof SENTIMENT_COLORS] || '#9ca3af',
    }));
  }, [chartData]);

  // Parse Markdown Report html safely
  const parsedMarkdownHtml = useMemo(() => {
    if (!reportDraft) {
      return marked.parse(`# Executive Summary: ${startupIdea || 'Market Concept'}\n\nAnalyzing market data and generating competitive strategic benchmarks...`, { breaks: true });
    }
    try {
      return marked.parse(reportDraft, { breaks: true });
    } catch {
      return reportDraft;
    }
  }, [reportDraft, startupIdea]);

  // Full Download URL
  const reportUrl = currentJob?.report_download_url || currentJob?.report_pdf_path;
  const downloadUrl = reportUrl
    ? reportUrl.startsWith('http')
      ? reportUrl
      : `${apiBaseUrl}${reportUrl}`
    : '#';

  const handlePrintReport = () => {
    if (downloadUrl !== '#') {
      const printWindow = window.open(downloadUrl, '_blank');
      if (printWindow) printWindow.focus();
    }
  };

  return (
    <div className="w-full space-y-8 my-8 animate-fadeIn">
      {/* Header Bar with Download Action */}
      <div className="bg-slate-900/90 rounded-2xl p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border border-emerald-500/30 shadow-xl">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400 bg-emerald-950/80 border border-emerald-800/60 px-2.5 py-0.5 rounded-full">
              Intelligence Report
            </span>
            <span className="text-xs text-slate-400">• {currentJob.status === 'completed' ? 'Export Ready' : 'Processing...'}</span>
          </div>
          <h2 className="font-bold text-xl md:text-2xl text-slate-100">
            Market Research & Strategic Synthesis
          </h2>
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto">
          {downloadUrl !== '#' && (
            <a
              href={downloadUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 md:flex-initial inline-flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold py-3 px-6 rounded-xl shadow-lg shadow-emerald-950/40 transition-all hover:scale-[1.02] active:scale-[0.98]"
            >
              <Download className="w-4 h-4" />
              <span>Download PDF Report</span>
              <ExternalLink className="w-3.5 h-3.5 opacity-70" />
            </a>
          )}

          <button
            onClick={handlePrintReport}
            className="p-3 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl transition-all"
            title="Open printable report view"
          >
            <Printer className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Visual Data Dashboard Grid */}
      {chartData && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Market Size Card (TAM / SAM / SOM) */}
          <div className="bg-slate-900/90 rounded-2xl p-6 border border-slate-800 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-lg bg-emerald-950 border border-emerald-800/60 flex items-center justify-center text-emerald-400">
                  <TrendingUp className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="font-semibold text-slate-100 text-base">
                    Market Opportunity (TAM / SAM / SOM)
                  </h3>
                  <p className="text-xs text-slate-400">Estimated global revenue potential in USD</p>
                </div>
              </div>
            </div>

            {/* TAM SAM SOM Quick Stat Cards */}
            {chartData.market_size && (
              <div className="grid grid-cols-3 gap-2 mb-6 text-center">
                <div className="bg-slate-950 border border-slate-800 p-2.5 rounded-xl">
                  <span className="text-[10px] text-slate-400 font-semibold block uppercase">TAM</span>
                  <span className="text-sm md:text-base font-bold text-slate-100">
                    {formatCurrency(chartData.market_size.tam)}
                  </span>
                </div>
                <div className="bg-slate-950 border border-slate-800 p-2.5 rounded-xl">
                  <span className="text-[10px] text-emerald-400 font-semibold block uppercase">SAM</span>
                  <span className="text-sm md:text-base font-bold text-emerald-300">
                    {formatCurrency(chartData.market_size.sam)}
                  </span>
                </div>
                <div className="bg-slate-950 border border-slate-800 p-2.5 rounded-xl">
                  <span className="text-[10px] text-teal-400 font-semibold block uppercase">SOM (3-Yr)</span>
                  <span className="text-sm md:text-base font-bold text-teal-200">
                    {formatCurrency(chartData.market_size.som)}
                  </span>
                </div>
              </div>
            )}

            {/* Recharts Bar Chart */}
            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={marketSizeData} layout="vertical" margin={{ top: 5, right: 30, left: 10, bottom: 5 }}>
                  <XAxis type="number" tickFormatter={(v) => formatCurrency(v)} stroke="#78716c" fontSize={11} />
                  <YAxis type="category" dataKey="name" stroke="#a8a29e" fontSize={11} width={100} />
                  <Tooltip 
                    formatter={(val: number) => [formatCurrency(val), 'Market Value']}
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#f8fafc' }}
                  />
                  <Bar dataKey="value" radius={[0, 8, 8, 0]} barSize={24}>
                    {marketSizeData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Customer Sentiment Distribution Card */}
          <div className="bg-slate-900/90 rounded-2xl p-6 border border-slate-800 flex flex-col shadow-lg">
            <div className="flex items-center gap-2.5 mb-4">
              <div className="w-8 h-8 rounded-lg bg-teal-950 border border-teal-800/60 flex items-center justify-center text-teal-400">
                <PieIcon className="w-4 h-4" />
              </div>
              <div>
                <h3 className="font-semibold text-slate-100 text-base">
                  Customer & Social Sentiment
                </h3>
                <p className="text-xs text-slate-400">Feedback polarity extracted from target demographics</p>
              </div>
            </div>

            <div className="flex-1 flex flex-col md:flex-row items-center justify-center gap-4">
              <div className="h-52 w-52 shrink-0">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={sentimentPieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={50}
                      outerRadius={75}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {sentimentPieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip 
                      formatter={(val: number) => [`${val}%`, 'Share']}
                      contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#f8fafc' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              {/* Sentiment Legend */}
              <div className="space-y-3 w-full md:w-auto">
                {sentimentPieData.map((s) => (
                  <div key={s.name} className="flex items-center justify-between gap-4 bg-slate-950 border border-slate-800 px-3 py-2 rounded-xl text-xs">
                    <div className="flex items-center gap-2">
                      <span className="w-3 h-3 rounded-full" style={{ backgroundColor: s.color }} />
                      <span className="text-slate-300 font-medium">{s.name} Sentiment</span>
                    </div>
                    <span className="font-bold text-slate-100 font-mono">{s.value}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Markdown Report View Card */}
      <div className="bg-slate-900/90 rounded-2xl p-6 md:p-8 border border-slate-800 shadow-2xl">
        <div className="flex items-center gap-2 pb-4 mb-6 border-b border-slate-800 text-slate-300">
          <FileText className="w-5 h-5 text-emerald-400" />
          <h3 className="font-bold text-lg text-slate-100">
            Full Autonomous Market Report
          </h3>
        </div>

        {/* Formatted Markdown Content */}
        <div 
          className="prose prose-invert max-w-none 
            prose-headings:font-semibold prose-headings:text-slate-100 prose-headings:tracking-tight
            prose-h1:text-2xl prose-h1:text-emerald-400 prose-h1:border-b prose-h1:border-slate-800 prose-h1:pb-3
            prose-h2:text-xl prose-h2:text-emerald-300 prose-h2:mt-6 prose-h2:mb-3
            prose-h3:text-lg prose-h3:text-slate-200
            prose-p:text-slate-300 prose-p:leading-relaxed prose-p:text-sm md:prose-p:text-base
            prose-li:text-slate-300 prose-li:text-sm md:prose-li:text-base
            prose-strong:text-slate-100 prose-strong:font-semibold
            prose-code:text-emerald-300 prose-code:bg-slate-950 prose-code:px-1.5 prose-code:py-0.5 prose-code:rounded
          "
          dangerouslySetInnerHTML={{ __html: parsedMarkdownHtml }}
        />
      </div>
    </div>
  );
};
