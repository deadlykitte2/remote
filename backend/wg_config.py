"""
Write WireGuard server config (wg0.conf) with all peers.
Call this when a router is added/removed so the VPN server picks up new peers.
"""
import os
from pathlib import Path

from config import get_settings

settings = get_settings()


def get_next_client_ip(existing_ips: list[str]) -> str:
    """Return next free /32 in wg_network (e.g. 10.13.0.0/24 -> 10.13.0.2, .3, ...)."""
    base = settings.wg_network.split("/")[0]
    prefix = ".".join(base.split(".")[:3])  # 10.13.0
    used = set()
    for ip in existing_ips:
        used.add(ip.strip().split("/")[0])
    for i in range(2, 255):
        candidate = f"{prefix}.{i}"
        if candidate not in used:
            return f"{candidate}/32"
    raise ValueError("No free IP in VPN subnet")


def format_peer(public_key: str, client_ip: str) -> str:
    return (
        f"[Peer]\n"
        f"PublicKey = {public_key}\n"
        f"AllowedIPs = {client_ip}\n"
    )


def write_wg_config(
    server_private_key: str,
    server_public_key: str,
    peers: list[tuple[str, str]],  # (public_key, allowed_ips)
) -> None:
    """
    Write full wg0.conf. peers = [(public_key, allowed_ips), ...].
    """
    path = Path(settings.wg_config_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "[Interface]",
        f"PrivateKey = {server_private_key}",
        f"Address = {settings.wg_network.replace('0/24', '1/24')}",  # server = .1
        f"ListenPort = {settings.wg_server_port}",
        "",
    ]
    for pub, allowed in peers:
        lines.append(format_peer(pub, allowed).strip())
        lines.append("")
    content = "\n".join(lines).strip() + "\n"
    path.write_text(content, encoding="utf-8")


def ensure_server_keys_path() -> Path:
    """Path to store server keys (one-time generation)."""
    base = Path(settings.wg_config_path).parent
    return base / "server_keys.txt"
