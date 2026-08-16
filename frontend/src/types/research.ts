export interface MarketSize {
  tam: number;
  sam: number;
  som: number;
  growth_rate: string;
}

export interface CompetitorData {
  name: string;
  price: number;
  market_share: number;
  features_count: number;
  sentiment_score: number;
}

export interface MarketSentiment {
  positive: number;
  neutral: number;
  negative: number;
  key_drivers: string[];
}

export interface ChartData {
  market_size: MarketSize;
  competitors: CompetitorData[];
  sentiment: MarketSentiment;
}

export interface ResearchJobStatus {
  job_id: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  current_node: string;
  report_download_url?: string | null;
  report_pdf_path?: string | null;
  chart_data?: ChartData | null;
  error?: string | null;
}

export interface SettingsConfig {
  githubToken: string;
  openrouterKey: string;
  geminiKey: string;
  minimaxKey: string;
  tavilyKey: string;
  groqKey: string;
  apiBaseUrl: string;
}
