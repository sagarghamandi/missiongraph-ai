import axios from "axios";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = typeof window !== "undefined" ? localStorage.getItem("mg_token") : null;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("mg_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ── Auth ──────────────────────────────────────────────────────────────────────
export const authApi = {
  login: (email: string, password: string) =>
    api.post("/auth/token", new URLSearchParams({ username: email, password }), {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    }),
  me: () => api.get("/auth/me"),
};

// ── Core ──────────────────────────────────────────────────────────────────────
export const coreApi = {
  health: () => api.get("/core/health"),
  missionApps: () => api.get("/core/mission-apps"),
  datasets: () => api.get("/core/datasets"),
  auditLog: (skip = 0, limit = 100) => api.get(`/core/audit?skip=${skip}&limit=${limit}`),
};

// ── VendorGraph ───────────────────────────────────────────────────────────────
export const vendorApi = {
  list: (params?: { risk_tier?: string; search?: string }) =>
    api.get("/vendorgraph/vendors", { params }),
  get: (id: string) => api.get(`/vendorgraph/vendors/${id}`),
  score: (id: string) => api.post(`/vendorgraph/vendors/${id}/score`),
  scoreAll: () => api.post("/vendorgraph/vendors/undefined/score-all"),
  graph: () => api.get("/vendorgraph/graph"),
  aiQuery: (body: { query_type: string; vendor_id?: string; user_prompt?: string }) =>
    api.post("/vendorgraph/ai/query", body),
  reviewQueue: () => api.get("/vendorgraph/review/queue"),
  submitReview: (body: { recommendation_id: string; status: string; notes?: string }) =>
    api.post("/vendorgraph/review", body),
  generateReport: () => api.post("/vendorgraph/report"),
  getReportHtml: (id: string) => api.get(`/vendorgraph/report/${id}/html`),
  auditLog: (skip = 0, limit = 100) => api.get(`/vendorgraph/audit?skip=${skip}&limit=${limit}`),
};

// ── OrganizationTwin ──────────────────────────────────────────────────────────
export const orgApi = {
  listOrgUnits: () => api.get("/organizationtwin/org-units"),
  getOrgUnit: (id: string) => api.get(`/organizationtwin/org-units/${id}`),
  scoreOrgUnit: (id: string) => api.post(`/organizationtwin/org-units/${id}/score`),
  listWorkflows: () => api.get("/organizationtwin/workflows"),
  getWorkflow: (id: string) => api.get(`/organizationtwin/workflows/${id}`),
  automationCandidates: () => api.get("/organizationtwin/automation-candidates"),
  manualWork: () => api.get("/organizationtwin/manual-work"),
  simulate: (body: { scenario_type: string; parameters: Record<string, unknown> }) =>
    api.post("/organizationtwin/simulate", body),
  aiQuery: (body: { query_type: string; org_unit_id?: string; user_prompt?: string }) =>
    api.post("/organizationtwin/ai/query", body),
  generateReport: () => api.post("/organizationtwin/report"),
  getReportHtml: (id: string) => api.get(`/organizationtwin/report/${id}/html`),
};
