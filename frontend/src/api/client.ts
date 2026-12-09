import axios from "axios";
import { supabase } from "../lib/supabase";

export const DEMO_TOKEN_KEY = "medinexus_demo_token";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1",
  timeout: 20000,
  headers: { "Content-Type": "application/json" }
});

api.interceptors.request.use(async config => {
  const demoToken = sessionStorage.getItem(DEMO_TOKEN_KEY);
  if (demoToken) {
    config.headers.Authorization = `Bearer ${demoToken}`;
    return config;
  }

  const { data } = supabase ? await supabase.auth.getSession() : { data: { session: null } };
  const token = data.session?.access_token;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (detail) return JSON.stringify(detail);
    if (error.code === "ERR_NETWORK") return "Cannot reach the backend. Check that FastAPI is running and the API URL is correct.";
    return error.message;
  }
  return error instanceof Error ? error.message : "Something went wrong.";
}

export async function getList<T = Record<string, unknown>>(path: string, params?: Record<string, unknown>): Promise<T[]> {
  const response = await api.get(path, { params });
  const body = response.data;
  if (Array.isArray(body)) return body as T[];
  if (Array.isArray(body?.data)) return body.data as T[];
  if (Array.isArray(body?.items)) return body.items as T[];
  if (Array.isArray(body?.results)) return body.results as T[];
  return [];
}

export async function getSummary(path: string): Promise<Record<string, unknown>> {
  const response = await api.get(path);
  return response.data && typeof response.data === "object" ? response.data : {};
}