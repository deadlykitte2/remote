"""
WireGuard key generation using X25519 (WireGuard-compatible).
Pure Python; works on any Ubuntu/Debian and in Docker without wg binary.
"""
import base64
from typing import Tuple

from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization


def generate_wireguard_keypair() -> Tuple[str, str]:
    """Generate X25519 key pair; returns (private_key_b64, public_key_b64) for WireGuard."""
    private_key = x25519.X25519PrivateKey.generate()
    public_key = private_key.public_key()

    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )

    private_b64 = base64.b64encode(private_bytes).decode("ascii").strip()
    public_b64 = base64.b64encode(public_bytes).decode("ascii").strip()
    return private_b64, public_b64
