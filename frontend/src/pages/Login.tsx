import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { login } from "../api";

type Props = { onLogin: (u: { id: number; email: string }) => void };

export default function Login({ onLogin }: Props) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await login(email, password);
      localStorage.setItem("token", res.access_token);
      const { me } = await import("../api");
      const u = await me();
      onLogin(u);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 360, margin: "4rem auto", padding: "1.5rem" }}>
      <h1 style={{ marginBottom: "1.5rem" }}>Sign in</h1>
      <form onSubmit={handleSubmit}>
        {error && <div style={{ color: "#f87171", marginBottom: "0.75rem" }}>{error}</div>}
        <div style={{ marginBottom: "1rem" }}>
          <label style={{ display: "block", marginBottom: 4, color: "#94a3b8" }}>Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            style={{ width: "100%", padding: "0.5rem", background: "#1e293b", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }}
          />
        </div>
        <div style={{ marginBottom: "1rem" }}>
          <label style={{ display: "block", marginBottom: 4, color: "#94a3b8" }}>Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            style={{ width: "100%", padding: "0.5rem", background: "#1e293b", border: "1px solid #334155", borderRadius: 6, color: "#e2e8f0" }}
          />
        </div>
        <button type="submit" disabled={loading} style={{ width: "100%", padding: "0.6rem", background: "#2563eb", border: "none", borderRadius: 6, color: "white", cursor: loading ? "not-allowed" : "pointer" }}>
          {loading ? "Signing in…" : "Sign in"}
        </button>
      </form>
      <p style={{ marginTop: "1rem", color: "#94a3b8" }}>
        No account? <Link to="/register">Register</Link>
      </p>
      <p style={{ marginTop: "0.5rem", fontSize: "0.85rem", color: "#64748b" }}>
        Test login: admin@localhost / admin
      </p>
    </div>
  );
}
