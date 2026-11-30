import type { AnalyzeResponse, Badge, CalcResponse, Dashboard, Redemption, RewardsData, Scan, User } from "../types";

const BASE = (import.meta.env.VITE_API_URL as string | undefined) ?? "http://127.0.0.1:8000";
const TOKEN_KEY = "ecoscan_token";

export const tokenStore = {
  get: () => { try { return localStorage.getItem(TOKEN_KEY); } catch { return null; } },
  set: (t: string) => { try { localStorage.setItem(TOKEN_KEY, t); } catch { /* ignore */ } },
  clear: () => { try { localStorage.removeItem(TOKEN_KEY); } catch { /* ignore */ } },
};

let onUnauthorized: () => void = () => {};
export const setUnauthorizedHandler = (fn: () => void) => { onUnauthorized = fn; };

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = tokenStore.get();
  let res: Response;
  try {
    res = await fetch(BASE + path, { ...init, headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(init.headers ?? {}) } });
  } catch {
    throw new Error("Cannot reach the server. Is the backend running?");
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && token && !path.startsWith("/api/auth/login")) onUnauthorized();
    const d = body?.detail;
    throw new Error(typeof d === "string" ? d : Array.isArray(d) ? "Invalid input. Please check the values." : "Request failed");
  }
  return body as T;
}

const send = (method: string, data: unknown): RequestInit => ({ method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });

export const api = {
  signup: (name: string, email: string, password: string) => request<{ token: string; user: User }>("/api/auth/signup", send("POST", { name, email, password })),
  login: (email: string, password: string) => request<{ token: string; user: User }>("/api/auth/login", send("POST", { email, password })),
  me: () => request<{ user: User }>("/api/auth/me"),
  updateName: (name: string) => request<{ user: User }>("/api/auth/me", send("PATCH", { name })),
  forgotPassword: (email: string) => request<{ message: string }>("/api/auth/forgot-password", send("POST", { email })),
  changePasswordLink: () => request<{ message: string }>("/api/auth/change-password-link", send("POST", {})),
  resetPassword: (token: string, password: string) => request<{ message: string }>("/api/auth/reset-password", send("POST", { token, password })),
  analyze(file: File) { const f = new FormData(); f.append("file", file); return request<AnalyzeResponse>("/api/analyze", { method: "POST", body: f }); },
  calculate: (data: { category: string; material: string; weight_kg: number; material_source: "ai" | "user"; color: string; description: string }) =>
    request<CalcResponse>("/api/calculate", send("POST", data)),
  history: () => request<{ scans: Scan[] }>("/api/history"),
  dashboard: () => request<Dashboard>("/api/dashboard"),
  badges: () => request<{ badges: Badge[] }>("/api/badges"),
  rewards: () => request<RewardsData>("/api/rewards"),
  redeem: (offer_id: string) => request<{ redemption: Redemption; balance: number }>("/api/rewards/redeem", send("POST", { offer_id })),
  useCoupon: (id: number) => request<{ redemption: Redemption }>(`/api/rewards/redemptions/${id}/use`, { method: "POST" }),
};
