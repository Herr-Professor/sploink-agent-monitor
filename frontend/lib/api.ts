const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export interface DetectedIssue {
  type: string;
  severity: number;
  description: string;
  step_range?: number[];
}

export interface SessionSummary {
  session_id: string;
  status: "healthy" | "looping" | "drifting" | "failing";
  total_steps: number;
  success_count: number;
  failure_count: number;
  success_ratio: number;
  action_distribution: Record<string, number>;
  issues: DetectedIssue[];
  last_updated: number;
}

export interface Event {
  session_id: string;
  timestamp: number;
  step: number;
  action: string;
  input: string;
  output: string;
  metadata: { file?: string; status: string };
  event_hash: string;
}

export interface SessionDetail extends SessionSummary {
  events: Event[];
  recurrence_rate: number;
  drift_score: number;
  divergence_score: number;
  insights: string;
}

export async function fetchSessions(): Promise<SessionSummary[]> {
  const res = await fetch(`${API_BASE}/sessions`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch sessions");
  return res.json();
}

export async function fetchSession(id: string): Promise<SessionDetail> {
  const res = await fetch(`${API_BASE}/sessions/${encodeURIComponent(id)}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Session ${id} not found`);
  return res.json();
}
