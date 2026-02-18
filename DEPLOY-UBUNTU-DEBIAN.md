# Deploy on Ubuntu / Debian VPS

This guide covers hosting the **Remote MikroTik Management** stack on a single VPS running **Ubuntu 22.04/24.04** or **Debian 11/12**.

---

## 1. Server requirements

- **OS:** Ubuntu 22.04 LTS, 24.04 LTS, or Debian 11/12
- **RAM:** 1 GB minimum, 2 GB recommended
- **Disk:** 10 GB
- **Ports:** 80 (HTTP), 443 (HTTPS, optional), 1194/TCP (OpenVPN, default) or 51820/UDP (WireGuard)

---

## 2. Quick start with Docker (recommended)

### 2.1 Install Docker and Docker Compose

```bash
# Ubuntu
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a644 /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

On **Debian**, use the same steps but replace `ubuntu` with `debian` in the repo URL and use your Debian codename (e.g. `bookworm`).

### 2.2 Clone or upload the project

```bash
# If using git
git clone <your-repo> /opt/remotemikrotik
cd /opt/remotemikrotik
```

Or upload the project (backend, frontend, docker-compose.yml, etc.) to e.g. `/opt/remotemikrotik`.

### 2.3 Configure environment

```bash
cd /opt/remotemikrotik
cp .env.example .env
nano .env
```

Set at least:

- `SECRET_KEY` – e.g. `openssl rand -hex 32`
- `OVPN_ENDPOINT_HOST` – your VPS public IP or hostname (e.g. `vpn.example.com`) when using OpenVPN (default)
- `WG_ENDPOINT_HOST` – when using WireGuard (`VPN_BACKEND=wireguard`)

### 2.4 Build and run

```bash
sudo docker compose up -d --build
```

- **Frontend:** http://YOUR_VPS_IP (port 80)
- **API docs:** http://YOUR_VPS_IP/api/v1 (or http://YOUR_VPS_IP:8000/docs if you expose 8000)
- **OpenVPN (default):** TCP 1194 must be open. The backend writes `server.conf`, `pki/`, and `ccd/` into the shared volume. The `openvpn` service reads this config. Restart after adding the first router: `sudo docker compose restart openvpn`
- **WireGuard (optional):** Set `VPN_BACKEND=wireguard` and open UDP 51820. Use `docker compose --profile wireguard up -d` to start the WireGuard container.

### 2.5 OpenVPN – first router (default)

1. Register and log in to the dashboard.
2. Create an organization, a site, and add a router.
3. Click **Get script** and run the script on your MikroTik (any RouterOS 6.x or 7.x).
4. The backend generates PKI and writes `/etc/openvpn/server.conf` and client configs. Restart the OpenVPN container so it picks up the config:  
   `sudo docker compose restart openvpn`
5. Connect your laptop to the same OpenVPN (use a client config you create from the same CA/subnet) and open WinBox to the router’s VPN IP (e.g. `10.13.0.2`).

### 2.6 WireGuard (optional, RouterOS 7.16+)

1. Set `VPN_BACKEND=wireguard` in `.env` and run with profile: `docker compose --profile wireguard up -d`.
2. Add a router in the dashboard, get the script, and run it on the MikroTik (RouterOS 7.16+).
3. Restart WireGuard after the first router: `sudo docker compose restart wireguard`.
4. Connect to the VPN and use WinBox to the router’s VPN IP.

---

## 3. Run OpenVPN or WireGuard on the host (alternative)

If you prefer to run the VPN server on the host:

**OpenVPN (default)**

1. Comment out or remove the `openvpn` service in `docker-compose.yml`. Mount the host OpenVPN dir: add `- /etc/openvpn:/etc/openvpn` to backend volumes.
2. Start the stack, create the first router in the UI so the backend writes `server.conf`, `pki/`, and `ccd/` under `/etc/openvpn` on the host.
3. Install and start OpenVPN: `sudo apt-get install -y openvpn` then `sudo openvpn --config /etc/openvpn/server.conf --daemon` (or use a systemd unit). Restart after adding routers.

**WireGuard**

1. Install WireGuard: `sudo apt-get install -y wireguard`
2. Comment out the `wireguard` service and mount `/etc/wireguard` into the backend.
3. Create the first router so the backend writes `wg0.conf`, then run: `sudo wg-quick up wg0`
4. After adding/removing routers: `sudo wg syncconf wg0 <(sudo wg-quick strip wg0 < /etc/wireguard/wg0.conf)`

---

## 4. HTTPS (optional)

- Put **nginx** or **Caddy** on the host in front of the frontend container (reverse proxy to `localhost:80`), and obtain a certificate (e.g. Let’s Encrypt).
- Or use a separate HTTPS termination proxy (e.g. Cloudflare) and keep the app on HTTP behind it.

---

## 5. Firewall (UFW example)

```bash
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 1194/tcp    # OpenVPN (default)
# sudo ufw allow 51820/udp  # WireGuard (if VPN_BACKEND=wireguard)
sudo ufw allow 22/tcp
sudo ufw enable
```

---

## 6. Summary

| Item        | Location / command |
|------------|---------------------|
| App URL    | http://YOUR_VPS_IP  |
| API        | http://YOUR_VPS_IP/api/v1 |
| OpenVPN    | TCP 1194 (default; container or host) |
| WireGuard  | UDP 51820 (optional; use profile `wireguard`) |
| Config     | `.env` and `docker-compose.yml` |
| Data       | Docker volumes `backend_data`, `openvpn_config`, `wireguard_config` |

After deployment, create an account, create an organization and site, add a router, and use **Get script** to configure the MikroTik (OpenVPN works on all RouterOS versions). Then connect over the VPN and use WinBox/SSH to the router’s VPN IP.
