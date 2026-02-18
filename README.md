# Remote MikroTik Management

Secure remote management for MikroTik routers over **OpenVPN** or **WireGuard**. Deploy on a single **Ubuntu or Debian** VPS; no public IPs needed at customer sites.

## Features

- **Dashboard:** Register, create organizations/sites, add routers, get one-click RouterOS scripts
- **OpenVPN (default):** Works on **all RouterOS versions** (6.x and 7.x). Each router gets a unique client cert and VPN IP (e.g. `10.13.0.0/24`). You connect to the same VPN and use WinBox/SSH to the router’s VPN IP.
- **WireGuard (optional):** RouterOS 7.16+ only; set `VPN_BACKEND=wireguard` if you prefer it.
- **VPS-ready:** Docker Compose for backend + frontend + OpenVPN (or WireGuard) server; or run VPN on the host

## Quick start (local dev)

```bash
# Backend
cd backend && pip install -r requirements.txt && uvicorn main:app --reload

# Frontend (new terminal)
cd frontend && npm install && npm run dev
```

- App: http://localhost:5173  
- API: http://localhost:8000/docs  

## Deploy on Ubuntu/Debian VPS

1. Copy `.env.example` to `.env` and set `SECRET_KEY` and `OVPN_ENDPOINT_HOST` (your VPS IP or hostname; or `WG_ENDPOINT_HOST` if using WireGuard).
2. Run:

   ```bash
   docker compose up -d --build
   ```

3. Open http://YOUR_VPS_IP, register, create org/site, add a router, click **Get script**, and run the script on the MikroTik.
4. **OpenVPN (default):** Open TCP port **1194** for OpenVPN. **WireGuard:** Open UDP **51820**. Optionally run the VPN server on the host—see [DEPLOY-UBUNTU-DEBIAN.md](DEPLOY-UBUNTU-DEBIAN.md).

Full steps, firewall, and HTTPS: **[DEPLOY-UBUNTU-DEBIAN.md](DEPLOY-UBUNTU-DEBIAN.md)**.

## Project layout

| Path | Description |
|------|--------------|
| `backend/` | FastAPI app: auth, orgs, sites, routers, OpenVPN/WireGuard key and config generation |
| `frontend/` | React (Vite) dashboard: login, sites, routers, get script |
| `docker-compose.yml` | Backend, frontend, OpenVPN server (default), optional WireGuard |
| `REMOTE-MIKROTIK-MANAGEMENT-PLAN.md` | Product and architecture plan |
| `DEPLOY-UBUNTU-DEBIAN.md` | VPS deployment guide |

## Requirements

- **MikroTik:** Any RouterOS 6.x or 7.x (OpenVPN client). WireGuard requires RouterOS 7.16+.
- **Server:** Ubuntu 22.04/24.04 or Debian 11/12; Docker recommended. OpenVPN server needs `openssl` (for `dhparam`) on the host or in the backend container.

## License

Use and modify as needed for your project.
