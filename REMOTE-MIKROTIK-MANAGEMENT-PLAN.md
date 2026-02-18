# Remote MikroTik Management Platform — Layout Plan

**Purpose:** Commercial remote management system for MikroTik routers using VPN (OpenVPN, SSTP, WireGuard).  
**Document version:** 1.0  
**Last updated:** 2025-02-17

---

## 1. Vision & Scope

| Item | Description |
|------|-------------|
| **Product** | SaaS platform for secure remote access and management of MikroTik routers from a single dashboard. |
| **Target users** | MSPs, IT teams, network admins managing multiple sites. |
| **Core value** | Centralized VPN-based access, one-click onboarding, no need for public IPs or complex firewall rules at customer sites. |
| **Monetization** | Credit-based or per-router subscription; optional self-hosted tier. |

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           YOUR PLATFORM (CLOUD)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Web App   │  │   REST API  │  │  VPN Server │  │  Config / Script    │ │
│  │  (Dashboard)│  │  (Backend)  │  │ (WireGuard/ │  │  Generator          │ │
│  │             │  │             │  │  SSTP/OVPN) │  │                     │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
│         │                │                │                     │            │
│         └────────────────┴────────────────┴─────────────────────┘            │
│                                    │                                          │
│                          ┌─────────▼─────────┐                                 │
│                          │  Database + Auth  │                                 │
│                          │  (Users, Orgs,    │                                 │
│                          │   Routers, Keys)  │                                 │
│                          └──────────────────┘                                 │
└─────────────────────────────────────────────────────────────────────────────┘
         │                        │                        │
         │ (HTTPS)                 │ (VPN tunnel)           │ (VPN tunnel)
         ▼                        ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Admin / MSP     │    │  MikroTik Router │    │  MikroTik Router │
│  (Browser)       │    │  Site A (client) │    │  Site B (client) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 3. Core Components

### 3.1 Frontend (Dashboard)

| Component | Responsibility |
|-----------|----------------|
| **Auth** | Sign up, login, password reset, optional 2FA. |
| **Organizations** | Multi-tenant: orgs → sites → routers. |
| **Router registry** | Add router (name, site, optional notes). Generate and display onboarding script. |
| **Connection status** | Show online/offline (via VPN heartbeat or API probe). |
| **Access actions** | “Copy WinBox link,” “Copy SSH command,” “Download .rsc” for manual steps. |
| **Billing (later)** | Credits, plans, usage view. |

### 3.2 Backend (API + Services)

| Component | Responsibility |
|-----------|----------------|
| **REST API** | CRUD for users, orgs, sites, routers; auth (JWT or session). |
| **VPN service** | Create/revoke VPN users and keys; generate client configs (WireGuard, SSTP, or OpenVPN). |
| **Script generator** | RouterOS script templates (by protocol) that configure VPN client and optional firewall. |
| **Reachability / heartbeat** | Optional: lightweight ping or API check over VPN to mark router online. |
| **Router automation (phase 2)** | Call MikroTik REST API or SSH over VPN for backup, run script, read status. |

### 3.3 VPN Layer

| Option | Protocol | Use case |
|--------|----------|----------|
| **Primary** | WireGuard | Performance, simplicity, RouterOS 7.16+. |
| **Alternative** | SSTP | Port 443, firewall-friendly; Windows native. |
| **Alternative** | OpenVPN | Broad compatibility. |

**Decision:** Start with one (e.g. WireGuard); add SSTP or OpenVPN as second option.

### 3.4 Data Model (Minimal)

| Entity | Key fields |
|--------|------------|
| **User** | id, email, password_hash, org_id, role. |
| **Organization** | id, name, slug, billing_plan. |
| **Site** | id, org_id, name, address/notes. |
| **Router** | id, site_id, name, vpn_identity (e.g. public key or client id), last_seen, created_at. |
| **VpnCredential** | id, router_id, protocol, config_snapshot, private_data_encrypted. |

---

## 4. Phased Implementation

### Phase 1 — MVP (Weeks 1–8)

| # | Task | Deliverable |
|---|------|-------------|
| 1.1 | Project setup | Repo, env, DB, basic CI. |
| 1.2 | Auth & orgs | Sign up, login, create org, invite (optional). |
| 1.3 | Router registry | Add router, assign to site, store name/notes. |
| 1.4 | VPN server | Deploy WireGuard (or chosen protocol) on VPS; key generation per router. |
| 1.5 | Script generator | RouterOS script: add interface, peer, IP, route; output one-click copy. |
| 1.6 | Dashboard UI | List sites/routers, “Get script,” show connection status (basic). |
| 1.7 | Docs | Short “How to onboard” and “How to connect (WinBox/SSH)” for customers. |

**Exit criteria:** Admin can add a router, run generated script on MikroTik, connect to platform VPN, and open WinBox/SSH to router via tunnel.

### Phase 2 — Automation & Polish (Weeks 9–14)

| # | Task | Deliverable |
|---|------|-------------|
| 2.1 | Reach router over VPN | Resolve router IP in management network; optional REST/SSH helper. |
| 2.2 | Status & heartbeat | Periodic check; “last seen”; online/offline in UI. |
| 2.3 | Optional automation | Backup config (pull via API), run script, read system/resource. |
| 2.4 | Second VPN protocol | Add SSTP or OpenVPN as alternative; script gen for both. |
| 2.5 | Security & ops | Secrets in vault, rate limits, audit log for sensitive actions. |
| 2.6 | Billing | Plans, credits or per-router fee, Stripe (or similar). |

### Phase 3 — Scale & Commercial (Weeks 15+)

| # | Task | Deliverable |
|---|------|-------------|
| 3.1 | Multi-region / HA | VPN endpoints in 2+ regions; DB and API resilience. |
| 3.2 | Self-hosted option | Docker/compose or single-binary deploy for enterprise. |
| 3.3 | Integrations | Webhooks, optional RMM/PSA hooks. |
| 3.4 | Legal & support | ToS, privacy policy, export disclaimer; support process. |

---

## 5. Technology Suggestions

| Layer | Options |
|-------|---------|
| **Frontend** | React, Next.js, or Vue + Tailwind. |
| **Backend** | Node (Express/Fastify), Python (FastAPI), or Go (Fiber/Echo). |
| **Database** | PostgreSQL (users, orgs, routers, audit). |
| **VPN** | WireGuard (wireguard-go or kernel), OpenVPN (openvpn), SSTP (e.g. sstp-server). |
| **Hosting** | VPS (Hetzner, DigitalOcean, etc.) for app + VPN; separate DB if needed. |
| **Auth** | JWT or session; optional: Auth0, Clerk, or Supabase Auth. |

---

## 6. File & Repo Layout (Suggested)

```
remote/
├── README.md
├── REMOTE-MIKROTIK-MANAGEMENT-PLAN.md   # this plan
├── docs/
│   ├── architecture.md
│   └── onboarding-customer.md
├── backend/
│   ├── api/
│   ├── vpn/
│   ├── scripts/          # RouterOS script templates
│   └── ...
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── ...
│   └── ...
├── vpn-server/           # or infra/ for IaC
│   └── wireguard/
└── docker-compose.yml    # local dev
```

---

## 7. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| RouterOS version differences | Test on 7.x and 6.x; document minimum version; branch script by version if needed. |
| VPN key compromise | Rotate keys; store minimal secrets; encrypt at rest. |
| Abuse (crypto/mining) | ToS, rate limits, monitoring; optional IP allowlist per org. |
| Single region outage | Phase 3: multi-region VPN and DB. |

---

## 8. Success Metrics (MVP)

- Onboard a router in &lt; 5 minutes (sign up → script → connected).
- Uptime of VPN and API &gt; 99%.
- Zero credentials in logs or frontend.

---

## 9. Next Immediate Actions

1. **Confirm protocol:** WireGuard-first vs SSTP-first.
2. **Create repo** and add this plan under `docs/` or root.
3. **Spike:** One WireGuard server + one RouterOS 7 client + one generated script; validate end-to-end.
4. **Kick off Phase 1.1–1.2:** Backend + auth + org model.

---

*End of layout plan. Use this as the single source of truth for scope and phasing; update as decisions are made.*
