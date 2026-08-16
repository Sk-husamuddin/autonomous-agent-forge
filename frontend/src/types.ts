export interface MarketSize {
  tam: number;
  sam: number;
  som: number;
}

export interface SentimentDistribution {
  Positive: number;
  Neutral: number;
  Negative: number;
}

export interface CompetitorShare {
  name: string;
  share: number;
}

export interface ChartData {
  market_size: MarketSize;
  sentiment_distribution: SentimentDistribution;
  competitor_share?: CompetitorShare[];
}

export type JobStatus = 'pending' | 'running' | 'completed' | 'failed';

export interface ResearchJobResponse {
  job_id: string;
  status: JobStatus;
  current_node: string | null;
  report_download_url: string | null;
  report_pdf_path: string | null;
  report_draft?: string;
  chart_data: ChartData | null;
  error: string | null;
}

export interface PastSession {
  id: string;
  idea: string;
  timestamp: number;
  status: JobStatus;
  jobData?: ResearchJobResponse;
}

export interface AgentNode {
  id: string;
  label: string;
  description: string;
}

export interface HealthCheckResponse {
  status: string;
  service: string;
}
