import { ResearchJobStatus } from '../types/research';
import { SwarmState, RunSummary, TaskSpec } from '../types/codetest';

const getBaseUrl = (): string => {
  return localStorage.getItem('API_BASE_URL') || import.meta.env.VITE_API_URL || 'http://localhost:8000';
};

export const getApiBaseUrl = getBaseUrl;

export const researchApi = {
  async startJob(idea: string): Promise<{ job_id: string; status: string }> {
    const baseUrl = getBaseUrl();
    const res = await fetch(`${baseUrl}/api/research`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea }),
    });

    if (!res.ok) {
      const errText = await res.text().catch(() => '');
      throw new Error(`Failed to start research job (${res.status}): ${errText || res.statusText}`);
    }
    return res.json();
  },

  async getJobStatus(jobId: string): Promise<ResearchJobStatus> {
    const baseUrl = getBaseUrl();
    const res = await fetch(`${baseUrl}/api/research/${jobId}`);
    if (!res.ok) {
      const errText = await res.text().catch(() => '');
      throw new Error(`Failed to fetch job status (${res.status}): ${errText || res.statusText}`);
    }
    return res.json();
  },

  async checkHealth(): Promise<{ status: string; service: string }> {
    const baseUrl = getBaseUrl();
    const res = await fetch(`${baseUrl}/api/health`);
    if (!res.ok) {
      throw new Error(`Health check failed (${res.status})`);
    }
    return res.json();
  },
};

export const codetestApi = {
  async startRun(task: TaskSpec & { max_iterations?: number }): Promise<{ run_id: string; status: string }> {
    const baseUrl = getBaseUrl();
    const res = await fetch(`${baseUrl}/api/codetest/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        description: task.description,
        language: task.language || 'python',
        max_iterations: task.max_iterations || 5,
      }),
    });

    if (!res.ok) {
      const errText = await res.text().catch(() => '');
      throw new Error(`Failed to start swarm run (${res.status}): ${errText || res.statusText}`);
    }
    return res.json();
  },

  async getRun(runId: string): Promise<SwarmState> {
    const baseUrl = getBaseUrl();
    const res = await fetch(`${baseUrl}/api/codetest/run/${runId}`);
    if (!res.ok) {
      const errText = await res.text().catch(() => '');
      throw new Error(`Failed to fetch run state (${res.status}): ${errText || res.statusText}`);
    }
    return res.json();
  },

  async listRuns(): Promise<{ runs: RunSummary[] }> {
    const baseUrl = getBaseUrl();
    const res = await fetch(`${baseUrl}/api/codetest/runs`);
    if (!res.ok) {
      const errText = await res.text().catch(() => '');
      throw new Error(`Failed to list runs (${res.status}): ${errText || res.statusText}`);
    }
    return res.json();
  },
};
