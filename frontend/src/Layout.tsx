import { ReactNode } from "react";
import { Link } from "react-router-dom";

type Props = { user: { email: string }; onLogout: () => void; children: ReactNode };

export default function Layout({ user, onLogout, children }: Props) {
  return (
    <div style={{ maxWidth: 960, margin: "0 auto", padding: "1rem 1.5rem" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem", borderBottom: "1px solid #334155", paddingBottom: "0.75rem" }}>
        <Link to="/" style={{ color: "#f8fafc", textDecoration: "none", fontWeight: 600 }}>
          Remote MikroTik
        </Link>
        <span style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          <span style={{ color: "#94a3b8", fontSize: "0.9rem" }}>{user.email}</span>
          <button type="button" onClick={onLogout} style={{ padding: "0.35rem 0.75rem", background: "#334155", border: "none", borderRadius: 6, color: "#e2e8f0", cursor: "pointer" }}>
            Logout
          </button>
        </span>
      </header>
      <main>{children}</main>
    </div>
  );
}
