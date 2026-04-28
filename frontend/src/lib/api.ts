import axios from "axios";

export const api = axios.create({
  baseURL: "/api",
  timeout: 30000,
});

// ── Organizations ────────────────────────────────────────────────────────────
export const orgApi = {
  getAll: (params?: Record<string, unknown>) =>
    api.get("/organizations/", { params }).then((r) => r.data),
  getOne: (id: number) =>
    api.get(`/organizations/${id}`).then((r) => r.data),
  create: (data: Record<string, unknown>) =>
    api.post("/organizations/", data).then((r) => r.data),
  update: (id: number, data: Record<string, unknown>) =>
    api.put(`/organizations/${id}`, data).then((r) => r.data),
  delete: (id: number) =>
    api.delete(`/organizations/${id}`).then((r) => r.data),
};

// ── Locations ────────────────────────────────────────────────────────────────
export const locApi = {
  getStates: () => api.get("/locations/states").then((r) => r.data),
  getPostalCodes: (state?: string) =>
    api.get("/locations/postal-codes", { params: state ? { state } : {} }).then((r) => r.data),
  getAll: (params?: Record<string, unknown>) =>
    api.get("/locations/all", { params }).then((r) => r.data),
};

// ── Sheets ───────────────────────────────────────────────────────────────────
export const sheetApi = {
  stats: () => api.get("/sheets/stats").then((r) => r.data),
  downloadOrgs: () => window.open("/api/sheets/download/organizations", "_blank"),
  downloadLocs: () => window.open("/api/sheets/download/locations", "_blank"),
};

// ── Crawler ──────────────────────────────────────────────────────────────────
export const crawlerApi = {
  status: () => api.get("/crawler/status").then((r) => r.data),
  stop: () => api.post("/crawler/stop").then((r) => r.data),
  quickStart: (data: Record<string, unknown>) =>
    api.post("/crawler/quick-start", data).then((r) => r.data),
};
