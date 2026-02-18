"""
Generate RouterOS scripts: WireGuard (7.16+) or OpenVPN (all RouterOS versions).
"""
from config import get_settings

settings = get_settings()


def _escape_ros_string(pem: str) -> str:
    """Escape PEM for RouterOS: newlines -> \\n, backslash escape."""
    return pem.strip().replace("\\", "\\\\").replace("\r\n", "\n").replace("\n", "\\n")


def generate_openvpn_script(
    client_cn: str,
    client_crt_pem: str,
    client_key_pem: str,
    ca_crt_pem: str,
    client_ip: str,
    server_endpoint: str,
    server_port: int,
) -> str:
    """
    RouterOS script: add CA and client cert, then add OVPN client.
    Works on RouterOS 6.x and 7.x. Uses TCP (MikroTik default).
    """
    ca_esc = _escape_ros_string(ca_crt_pem)
    crt_esc = _escape_ros_string(client_crt_pem)
    key_esc = _escape_ros_string(client_key_pem)
    auth = settings.ovpn_auth.lower()
    cipher = settings.ovpn_cipher.lower().replace("-", "-")  # AES-256-CBC -> aes256-cbc
    return f"""# Remote MikroTik Management - OpenVPN client (all RouterOS versions)
# Run in Terminal or paste in Winbox -> New Terminal

# Remove existing if re-running this script
/certificate remove [find name=remote-mgmt-client]
/certificate remove [find name=remote-mgmt-ca]
/interface ovpn-client remove [find name=ovpn-remote]

/certificate add name=remote-mgmt-ca certificate="{ca_esc}"
/certificate add name=remote-mgmt-client certificate="{crt_esc}" private-key="{key_esc}"

/interface ovpn-client add name=ovpn-remote certificate=remote-mgmt-client connect-to={server_endpoint} port={server_port} protocol=tcp auth={auth} cipher={cipher} disabled=no

/ip address add interface=ovpn-remote address={client_ip}
"""


def generate_wireguard_script(
    client_private_key: str,
    client_ip: str,
    server_public_key: str,
    server_endpoint: str,
    server_port: int,
) -> str:
    """
    Returns a RouterOS script that:
    - Creates WireGuard interface
    - Adds peer (our server)
    - Sets address and optional route
    """
    return f"""# Remote MikroTik Management - WireGuard client
# Run this script on your MikroTik (RouterOS 7.16+) via Terminal or Winbox

/interface wireguard add name=wg-remote private-key="{client_private_key}" listen-port=0

/interface wireguard peers add interface=wg-remote public-key="{server_public_key}" endpoint-address={server_endpoint} endpoint-port={server_port} allowed-address=10.13.0.0/24 persistent-keepalive=25

/ip address add interface=wg-remote address={client_ip}

# Optional: allow Winbox/SSH from VPN only (uncomment if you want)
# /ip firewall filter add chain=input in-interface=wg-remote action=accept place-before=0 comment="Allow from management VPN"
"""


def get_winbox_hint(client_ip: str) -> str:
    return f"WinBox: connect to {client_ip} (over VPN) on port 8291"


def get_ssh_hint(client_ip: str) -> str:
    return f"SSH: ssh admin@{client_ip} (over VPN)"
