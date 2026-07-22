import { ResearchRun, ResearchRunListItem } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`API error ${res.status}: ${body || res.statusText}`);
  }
  return res.json() as Promise<T>;
}

export async function createResearch(
  question: string,
  sourceLimit?: number
): Promise<{ id: string; status: string; question: string }> {
  const res = await fetch(`${API_URL}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, source_limit: sourceLimit }),
  });
  return handleResponse(res);
}

export async function getResearch(runId: string): Promise<ResearchRun> {
  const res = await fetch(`${API_URL}/api/research/${runId}`, { cache: "no-store" });
  return handleResponse(res);
}

export async function listResearch(): Promise<ResearchRunListItem[]> {
  const res = await fetch(`${API_URL}/api/research`, { cache: "no-store" });
  return handleResponse(res);
}

export async function deleteResearch(runId: string): Promise<void> {
  const res = await fetch(`${API_URL}/api/research/${runId}`, { method: "DELETE" });
  if (!res.ok && res.status !== 204) {
    throw new Error(`Failed to delete run ${runId}`);
  }
}

export function exportUrl(runId: string, format: "markdown" | "pdf" = "markdown"): string {
  return `${API_URL}/api/research/${runId}/export?format=${format}`;
}

export function eventsUrl(runId: string): string {
  return `${API_URL}/api/research/${runId}/events`;
}

export { API_URL };