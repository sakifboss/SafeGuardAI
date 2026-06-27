// Typed API client for the SafeGuard backend.
const BASE = process.env.NEXT_PUBLIC_API_URL || "";

async function http<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
    ...init,
  });
  if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`);
  return res.json() as Promise<T>;
}

export interface Incident {
  id: number; title: string; description: string; department: string;
  machine_name: string; location: string; status: string;
  severity: string | null; risk_score: number; category: string | null;
  hazards: string[] | null; operational_impact: string | null;
  safety_impact: string | null; corrective_actions: string[] | null;
  preventive_actions: string[] | null; ppe_recommendations: string[] | null;
  requires_shutdown: boolean; executive_summary: string | null;
  technical_summary: string | null; inspection_checklist: string[] | null;
  assigned_department: string | null; analysis_engine: string | null;
  created_at: string; tickets?: any[];
}

export const api = {
  dashboard: () => http<any>("/api/dashboard"),
  analytics: () => http<any>("/api/analytics"),
  incidents: (qs = "") => http<Incident[]>(`/api/incidents${qs}`),
  incident: (id: number) => http<Incident>(`/api/incident/${id}`),
  createIncident: (body: any) =>
    http<Incident>("/api/incident", { method: "POST", body: JSON.stringify(body) }),
  notifications: () => http<any[]>("/api/notifications"),
  tickets: () => http<any[]>("/api/tickets"),
};
