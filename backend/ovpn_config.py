"""
Write OpenVPN server config and client-config-dir (ccd) for fixed client IPs.
Server uses TCP (MikroTik OVPN client default); cipher/auth must be set (no NCP).
"""
import subprocess
from pathlib import Path

from config import get_settings

settings = get_settings()


def get_next_client_ip(existing_ips: list[str]) -> str:
    """Return next free /32 in ovpn_network (e.g. 10.13.0.2, .3, ...). Server is .1."""
    base = settings.ovpn_network.split("/")[0]
    prefix = ".".join(base.split(".")[:3])
    used = {ip.strip().split("/")[0] for ip in existing_ips}
    for i in range(2, 255):
        candidate = f"{prefix}.{i}"
        if candidate not in used:
            return f"{candidate}/32"
    raise ValueError("No free IP in VPN subnet")


def _ensure_dh() -> Path:
    """Generate DH params if missing (openssl dhparam)."""
    pki = Path(settings.ovpn_config_dir) / "pki"
    pki.mkdir(parents=True, exist_ok=True)
    dh_path = pki / "dh.pem"
    if dh_path.exists():
        return dh_path
    subprocess.run(
        ["openssl", "dhparam", "2048", "-out", str(dh_path)],
        check=True,
        capture_output=True,
        timeout=120,
    )
    return dh_path


def write_ovpn_server_config(peers: list[tuple[str, str]]) -> None:
    """
    Write server.conf and ccd files. peers = [(client_cn, client_ip_slash32), ...].
    client_cn is the filename in ccd (e.g. router-5); client_ip is e.g. 10.13.0.2/32.
    """
    base = Path(settings.ovpn_config_dir)
    base.mkdir(parents=True, exist_ok=True)
    ccd = base / "ccd"
    ccd.mkdir(parents=True, exist_ok=True)
    pki = base / "pki"
    _ensure_dh()

    # Server network: 10.13.0.0 255.255.255.0 -> server 10.13.0.1
    net = settings.ovpn_network.split("/")[0]
    prefix = ".".join(net.split(".")[:3])
    server_ip = f"{prefix}.1"
    netmask = "255.255.255.0"

    lines = [
        "port " + str(settings.ovpn_server_port),
        "proto tcp-server",
        "dev tun",
        "server " + prefix + ".0 " + netmask,
        "ca pki/ca.crt",
        "cert pki/server.crt",
        "key pki/server.key",
        "dh pki/dh.pem",
        "cipher " + settings.ovpn_cipher,
        "auth " + settings.ovpn_auth,
        "client-config-dir ccd",
        "keepalive 10 60",
        "persist-key",
        "persist-tun",
        "status /tmp/openvpn-status.log",
        "verb 3",
    ]
    content = "\n".join(lines) + "\n"
    (base / "server.conf").write_text(content, encoding="utf-8")

    for client_cn, client_ip in peers:
        # client_ip is 10.13.0.2/32 -> ifconfig-push 10.13.0.2 255.255.255.255
        ip_only = client_ip.split("/")[0]
        push_line = f"ifconfig-push {ip_only} {netmask}\n"
        (ccd / client_cn).write_text(push_line, encoding="utf-8")
