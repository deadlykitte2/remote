# Backend configuration - works with env vars on Ubuntu/Debian VPS
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Remote MikroTik Management"
    debug: bool = False

    # API
    api_prefix: str = "/api/v1"
    secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24h

    # Database (SQLite for single-VPS; set DATABASE_URL for PostgreSQL)
    database_url: str = "sqlite+aiosqlite:///./data/remotemikrotik.db"

    # VPN backend: "openvpn" (all RouterOS versions) or "wireguard" (RouterOS 7.16+)
    vpn_backend: str = "openvpn"

    # OpenVPN (used when vpn_backend=openvpn)
    ovpn_network: str = "10.13.0.0/24"  # VPN subnet; server gets .1, clients .2, .3, ...
    ovpn_server_port: int = 1194  # TCP (MikroTik OVPN client uses TCP by default)
    ovpn_endpoint_host: str = "localhost"  # VPS public IP or hostname
    ovpn_config_dir: str = "/etc/openvpn"  # server.conf + ccd + keys written here
    ovpn_cipher: str = "AES-256-CBC"
    ovpn_auth: str = "SHA256"

    # WireGuard (used when vpn_backend=wireguard)
    wg_config_path: str = "/etc/wireguard/wg0.conf"
    wg_interface: str = "wg0"
    wg_network: str = "10.13.0.0/24"
    wg_server_port: int = 51820
    wg_endpoint_host: str = "localhost"
    wg_server_private_key: str = ""
    wg_server_public_key: str = ""

    # Frontend (for CORS)
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
