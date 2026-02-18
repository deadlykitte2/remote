const API = "/api/v1";

function getToken(): string | null {
  return localStorage.getItem("token");
}

/** Extract error message from API error response (detail can be string or array of validation errors). */
function getErrorMessage(obj: unknown, fallback: string): string {
  if (!obj || typeof obj !== "object") return fallback;
  const d = (obj as { detail?: unknown }).detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d) && d.length > 0) {
    const first = d[0];
    if (first && typeof first === "object" && "msg" in first) return (first as { msg: string }).msg;
    if (typeof first === "string") return first;
  }
  return fallback;
}

export async function login(email: string, password: string) {
  let r: Response;
  try {
    r = await fetch(`${API}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
  } catch (err) {
    throw new Error("Cannot reach server. Check that the app is running and /api is proxied to the backend.");
  }
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(getErrorMessage(e, "Login failed"));
  }
  return r.json();
}

export async function register(email: string, password: string, full_name?: string) {
  let r: Response;
  try {
    r = await fetch(`${API}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password, full_name: full_name || "" }),
    });
  } catch (err) {
    throw new Error("Cannot reach server. Check that the app is running and /api is proxied to the backend.");
  }
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(getErrorMessage(e, `Registration failed (${r.status})`));
  }
  return r.json();
}

export async function me() {
  const t = getToken();
  if (!t) return null;
  const r = await fetch(`${API}/auth/me`, {
    headers: { Authorization: `Bearer ${t}` },
  });
  if (!r.ok) return null;
  return r.json();
}

export async function createOrg(name: string) {
  const r = await fetch(`${API}/organizations`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getToken()}`,
    },
    body: JSON.stringify({ name }),
  });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.detail || "Failed");
  }
  return r.json();
}

export async function listOrgs() {
  const r = await fetch(`${API}/organizations`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  });
  if (!r.ok) return [];
  return r.json();
}

export async function createSite(name: string, notes?: string) {
  const r = await fetch(`${API}/sites`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getToken()}`,
    },
    body: JSON.stringify({ name, notes: notes || "" }),
  });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.detail || "Failed");
  }
  return r.json();
}

export async function listSites() {
  const r = await fetch(`${API}/sites`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  });
  if (!r.ok) return [];
  return r.json();
}

export async function createRouter(name: string, site_id: number, notes?: string) {
  const r = await fetch(`${API}/routers`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getToken()}`,
    },
    body: JSON.stringify({ name, site_id, notes: notes || "" }),
  });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.detail || "Failed");
  }
  return r.json();
}

export async function listRouters(site_id?: number) {
  const q = site_id != null ? `?site_id=${site_id}` : "";
  const r = await fetch(`${API}/routers${q}`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  });
  if (!r.ok) return [];
  return r.json();
}

export async function getRouterScript(router_id: number) {
  const r = await fetch(`${API}/routers/${router_id}/script`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.detail || "Failed");
  }
  return r.json();
}
