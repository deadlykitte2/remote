"""
Load or generate WireGuard server key pair. Persist to file so we don't change server identity on restart.
"""
from pathlib import Path

from config import get_settings
from wireguard_utils import generate_wireguard_keypair

settings = get_settings()


def get_server_keys_path() -> Path:
    base = Path(settings.wg_config_path).parent
    return base / "server_keys.txt"


def get_or_create_server_keys() -> tuple[str, str]:
    """Return (private_key, public_key). Use env if set; else load from file or generate and save."""
    if settings.wg_server_private_key and settings.wg_server_public_key:
        return settings.wg_server_private_key, settings.wg_server_public_key
    path = get_server_keys_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        text = path.read_text(encoding="utf-8").strip()
        lines = [l.strip() for l in text.split("\n") if "=" in l]
        priv, pub = "", ""
        for line in lines:
            if line.startswith("private_key="):
                priv = line.split("=", 1)[1].strip()
            elif line.startswith("public_key="):
                pub = line.split("=", 1)[1].strip()
        if priv and pub:
            return priv, pub
    private_key, public_key = generate_wireguard_keypair()
    path.write_text(f"private_key={private_key}\npublic_key={public_key}\n", encoding="utf-8")
    return private_key, public_key
