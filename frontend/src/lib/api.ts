import type {
  ChatResponse,
  DocumentMeta,
  RuntimeSettings,
  TokenResponse,
} from "@/types";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token");
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(path, { ...options, headers });
  if (res.status === 401) {
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    window.location.href = "/";
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || res.statusText);
  }
  return res.json();
}

// Auth
export async function login(
  username: string,
  password: string
): Promise<TokenResponse> {
  const data = await request<TokenResponse>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  localStorage.setItem("token", data.access_token);
  localStorage.setItem("role", data.role);
  return data;
}

export function logout() {
  localStorage.removeItem("token");
  localStorage.removeItem("role");
}

export function isLoggedIn(): boolean {
  return !!getToken();
}

export function isAdmin(): boolean {
  if (typeof window === "undefined") return false;
  return localStorage.getItem("role") === "admin";
}

// Documents
export function fetchDocuments(): Promise<DocumentMeta[]> {
  return request("/api/documents/");
}

export function uploadFile(file: File): Promise<DocumentMeta> {
  const form = new FormData();
  form.append("file", file);
  return request("/api/documents/upload", { method: "POST", body: form });
}

export function deleteDocument(id: string): Promise<void> {
  return request(`/api/documents/${id}`, { method: "DELETE" });
}

export function reindexDocument(id: string): Promise<DocumentMeta> {
  return request(`/api/documents/${id}/reindex`, { method: "POST" });
}

// Chat
export function sendChat(
  query: string,
  topK?: number
): Promise<ChatResponse> {
  return request("/api/chat/", {
    method: "POST",
    body: JSON.stringify({ query, top_k: topK }),
  });
}

// Admin
export function fetchSettings(): Promise<RuntimeSettings> {
  return request("/api/admin/settings");
}

export function updateSettings(
  data: Partial<RuntimeSettings>
): Promise<RuntimeSettings> {
  return request("/api/admin/settings", {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export function fetchIntegrations(): Promise<{ available: string[] }> {
  return request("/api/admin/integrations");
}

export function triggerSync(
  connector: string,
  config: Record<string, string>
): Promise<{ status?: string; message?: string; synced?: number }> {
  return request("/api/admin/integrations/sync", {
    method: "POST",
    body: JSON.stringify({ connector, config }),
  });
}
