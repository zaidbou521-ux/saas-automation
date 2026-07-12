const BASE = import.meta.env.VITE_API_BASE || "";

function getToken() {
  return localStorage.getItem("access_token");
}

async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401) {
    localStorage.removeItem("access_token");
    window.location.href = "/login";
    return;
  }

  const isJson = res.headers.get("content-type")?.includes("application/json");
  const data = isJson ? await res.json() : null;

  if (!res.ok) {
    throw new Error(data?.detail || "حدث خطأ غير متوقع، حاول مرة أخرى");
  }
  return data;
}

export const api = {
  signup: (payload) => request("/api/auth/signup", { method: "POST", body: payload, auth: false }),
  login: (payload) => request("/api/auth/login", { method: "POST", body: payload, auth: false }),
  me: () => request("/api/auth/me"),

  googleConnections: () => request("/api/integrations/google/connections"),
  googleConnectUrl: () => request("/api/integrations/google/connect"),

  instagramConnections: () => request("/api/integrations/instagram/connections"),
  instagramConnectUrl: () => request("/api/integrations/instagram/connect"),

  summary: () => request("/api/automations/summary"),
  listAutomations: () => request("/api/automations"),
  createAutomation: (payload) => request("/api/automations", { method: "POST", body: payload }),
  runNow: (id) => request(`/api/automations/${id}/run-now`, { method: "POST" }),
  toggleAutomation: (id) => request(`/api/automations/${id}/toggle`, { method: "PATCH" }),
  listPosts: (id) => request(`/api/automations/${id}/posts`),
};

export function saveToken(token) {
  localStorage.setItem("access_token", token);
}

export function clearToken() {
  localStorage.removeItem("access_token");
}

export function isLoggedIn() {
  return Boolean(getToken());
}
