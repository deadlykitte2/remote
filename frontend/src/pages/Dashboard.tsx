import { useEffect, useState } from "react";
import * as api from "../api";

type Site = { id: number; name: string; notes: string };
type Router = { id: number; name: string; notes: string; site_id: number; wg_client_ip: string };

export default function Dashboard() {
  const [orgs, setOrgs] = useState<{ id: number; name: string }[]>([]);
  const [sites, setSites] = useState<Site[]>([]);
  const [routers, setRouters] = useState<Router[]>([]);
  const [scriptModal, setScriptModal] = useState<{ router_id: number; script: string; winbox_hint: string; ssh_hint: string } | null>(null);
  const [newOrg, setNewOrg] = useState("");
  const [newSite, setNewSite] = useState("");
  const [newRouter, setNewRouter] = useState({ name: "", site_id: 0, notes: "" });
  const [error, setError] = useState("");

  async function load() {
    const [o, s, r] = await Promise.all([api.listOrgs(), api.listSites(), api.listRouters()]);
    setOrgs(o);
    setSites(s);
    setRouters(r);
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreateOrg(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (!newOrg.trim()) return;
    try {
      await api.createOrg(newOrg.trim());
      setNewOrg("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed");
    }
  }

  async function handleCreateSite(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (!newSite.trim()) return;
    try {
      await api.createSite(newSite.trim());
      setNewSite("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed");
    }
  }

  async function handleCreateRouter(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    if (!newRouter.name.trim() || !newRouter.site_id) return;
    try {
      await api.createRouter(newRouter.name.trim(), newRouter.site_id, newRouter.notes || undefined);
      setNewRouter({ name: "", site_id: 0, notes: "" });
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed");
    }
  }

  async function showScript(router_id: number) {
    setError("");
    try {
      const data = await api.getRouterScript(router_id);
      setScriptModal(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed");
    }
  }

  return (
    <div>
      <h2 style={{ marginBottom: "1rem" }}>Dashboard</h2>
      {error && <div style={{ color: "#f87171", marginBottom: "1rem" }}>{error}</div>}

      {orgs.length === 0 && (
        <section style={{ background: "#1e293b", padding: "1.25rem", borderRadius: 8, marginBottom: "1.5rem" }}>
          <h3 style={{ marginTop: 0 }}>Create organization</h3>
          <form onSubmit={handleCreateOrg} style={{ display: "flex", gap: "0.5rem" }}>
            <input type="text" value={newOrg} onChange={(e) => setNewOrg(e.target.value)} placeholder="Organization name" style={{ flex: 1, padding: "0.5rem", background: "#0f172a", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }} />
            <button type="submit" style={{ padding: "0.5rem 1rem", background: "#2563eb", border: "none", borderRadius: 6, color: "white", cursor: "pointer" }}>Create</button>
          </form>
        </section>
      )}

      <section style={{ background: "#1e293b", padding: "1.25rem", borderRadius: 8, marginBottom: "1.5rem" }}>
        <h3 style={{ marginTop: 0 }}>Sites</h3>
        <form onSubmit={handleCreateSite} style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem" }}>
          <input type="text" value={newSite} onChange={(e) => setNewSite(e.target.value)} placeholder="Site name" style={{ flex: 1, padding: "0.5rem", background: "#0f172a", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }} />
          <button type="submit" style={{ padding: "0.5rem 1rem", background: "#2563eb", border: "none", borderRadius: 6, color: "white", cursor: "pointer" }}>Add site</button>
        </form>
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {sites.map((s) => (
            <li key={s.id} style={{ padding: "0.35rem 0" }}>{s.name}</li>
          ))}
        </ul>
      </section>

      <section style={{ background: "#1e293b", padding: "1.25rem", borderRadius: 8, marginBottom: "1.5rem" }}>
        <h3 style={{ marginTop: 0 }}>Routers</h3>
        <form onSubmit={handleCreateRouter} style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", marginBottom: "1rem" }}>
          <input type="text" value={newRouter.name} onChange={(e) => setNewRouter((r) => ({ ...r, name: e.target.value }))} placeholder="Router name" style={{ padding: "0.5rem", background: "#0f172a", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }} />
          <select value={newRouter.site_id || ""} onChange={(e) => setNewRouter((r) => ({ ...r, site_id: Number(e.target.value) }))} style={{ padding: "0.5rem", background: "#0f172a", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }}>
            <option value="">Select site</option>
            {sites.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </select>
          <input type="text" value={newRouter.notes} onChange={(e) => setNewRouter((r) => ({ ...r, notes: e.target.value }))} placeholder="Notes (optional)" style={{ flex: 1, minWidth: 120, padding: "0.5rem", background: "#0f172a", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }} />
          <button type="submit" style={{ padding: "0.5rem 1rem", background: "#2563eb", border: "none", borderRadius: 6, color: "white", cursor: "pointer" }}>Add router</button>
        </form>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ textAlign: "left", borderBottom: "1px solid #334155" }}>
              <th style={{ padding: "0.5rem 0" }}>Name</th>
              <th style={{ padding: "0.5rem 0" }}>VPN IP</th>
              <th style={{ padding: "0.5rem 0" }}></th>
            </tr>
          </thead>
          <tbody>
            {routers.map((r) => (
              <tr key={r.id} style={{ borderBottom: "1px solid #334155" }}>
                <td style={{ padding: "0.5rem 0" }}>{r.name}</td>
                <td style={{ padding: "0.5rem 0", fontFamily: "monospace" }}>{r.wg_client_ip}</td>
                <td style={{ padding: "0.5rem 0" }}>
                  <button type="button" onClick={() => showScript(r.id)} style={{ padding: "0.35rem 0.75rem", background: "#334155", border: "none", borderRadius: 6, color: "#e2e8f0", cursor: "pointer" }}>Get script</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {scriptModal && (
        <div style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.7)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 10 }} onClick={() => setScriptModal(null)}>
          <div style={{ background: "#1e293b", padding: "1.5rem", borderRadius: 8, maxWidth: 560, width: "90%", maxHeight: "85vh", overflow: "auto" }} onClick={(e) => e.stopPropagation()}>
            <h3 style={{ marginTop: 0 }}>RouterOS script (VPN)</h3>
            <p style={{ color: "#94a3b8", fontSize: "0.9rem" }}>Run this in MikroTik Terminal or paste in Winbox → New Terminal. OpenVPN works on all RouterOS versions; WireGuard requires 7.16+.</p>
            <pre style={{ background: "#0f172a", padding: "1rem", borderRadius: 6, overflow: "auto", fontSize: "0.8rem", whiteSpace: "pre-wrap", wordBreak: "break-all" }}>{scriptModal.script}</pre>
            <p style={{ marginTop: "0.75rem", fontFamily: "monospace", fontSize: "0.9rem" }}>{scriptModal.winbox_hint}</p>
            <p style={{ fontFamily: "monospace", fontSize: "0.9rem" }}>{scriptModal.ssh_hint}</p>
            <button type="button" onClick={() => setScriptModal(null)} style={{ marginTop: "1rem", padding: "0.5rem 1rem", background: "#334155", border: "none", borderRadius: 6, color: "#e2e8f0", cursor: "pointer" }}>Close</button>
          </div>
        </div>
      )}
    </div>
  );
}
