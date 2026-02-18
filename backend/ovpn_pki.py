"""
OpenVPN PKI: CA, server cert, and per-client certs.
Uses cryptography; no external easy-rsa required.
"""
from pathlib import Path
from typing import Tuple

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from cryptography.hazmat.backends import default_backend

from config import get_settings

settings = get_settings()


def _get_pki_dir() -> Path:
    return Path(settings.ovpn_config_dir) / "pki"


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _make_ca_cert() -> Tuple[rsa.RSAPrivateKey, x509.Certificate]:
    """Generate CA key and self-signed cert."""
    key = rsa.generate_private_key(65537, 2048, default_backend())
    name = x509.Name([
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Remote MikroTik CA"),
        x509.NameAttribute(NameOID.COMMON_NAME, "remotemikrotik-ca"),
    ])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(x509.datetime_from_timestamp(0))
        .not_valid_after(x509.datetime_from_timestamp(86400 * 365 * 10))  # 10 years
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .sign(key, hashes.SHA256(), default_backend())
    )
    return key, cert


def _serialize_key(key: rsa.RSAPrivateKey) -> str:
    return key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")


def _serialize_cert(cert: x509.Certificate) -> str:
    return cert.public_bytes(serialization.Encoding.PEM).decode("utf-8")


def get_or_create_ca() -> Tuple[str, str]:
    """Return (ca_key_pem, ca_cert_pem). Creates and persists if needed."""
    pki = _get_pki_dir()
    _ensure_dir(pki)
    ca_key_path = pki / "ca.key"
    ca_cert_path = pki / "ca.crt"
    if ca_key_path.exists() and ca_cert_path.exists():
        return ca_key_path.read_text(encoding="utf-8"), ca_cert_path.read_text(encoding="utf-8")
    key, cert = _make_ca_cert()
    key_pem = _serialize_key(key)
    cert_pem = _serialize_cert(cert)
    ca_key_path.write_text(key_pem, encoding="utf-8")
    ca_cert_path.write_text(cert_pem, encoding="utf-8")
    return key_pem, cert_pem


def _make_server_cert(ca_key: rsa.RSAPrivateKey, ca_cert: x509.Certificate) -> Tuple[rsa.RSAPrivateKey, x509.Certificate]:
    key = rsa.generate_private_key(65537, 2048, default_backend())
    name = x509.Name([
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Remote MikroTik"),
        x509.NameAttribute(NameOID.COMMON_NAME, "openvpn-server"),
    ])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(ca_cert.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(x509.datetime_from_timestamp(0))
        .not_valid_after(x509.datetime_from_timestamp(86400 * 365 * 10))
        .add_extension(
            x509.SubjectAlternativeName([x509.DNSName("openvpn-server"), x509.DNSName("localhost")]),
            critical=False,
        )
        .sign(ca_key, hashes.SHA256(), default_backend())
    )
    return key, cert


def get_or_create_server_cert() -> Tuple[str, str]:
    """Return (server_key_pem, server_cert_pem)."""
    pki = _get_pki_dir()
    _ensure_dir(pki)
    key_path = pki / "server.key"
    cert_path = pki / "server.crt"
    if key_path.exists() and cert_path.exists():
        return key_path.read_text(encoding="utf-8"), cert_path.read_text(encoding="utf-8")
    ca_key_pem, ca_cert_pem = get_or_create_ca()
    ca_key = serialization.load_pem_private_key(ca_key_pem.encode(), password=None, backend=default_backend())
    ca_cert = x509.load_pem_x509_certificate(ca_cert_pem.encode(), default_backend())
    key, cert = _make_server_cert(ca_key, ca_cert)
    key_pem = _serialize_key(key)
    cert_pem = _serialize_cert(cert)
    key_path.write_text(key_pem, encoding="utf-8")
    cert_path.write_text(cert_pem, encoding="utf-8")
    return key_pem, cert_pem


def generate_client_cert(client_cn: str) -> Tuple[str, str, str]:
    """
    Generate client key and cert signed by CA. client_cn must be filesystem-safe (e.g. router-123).
    Returns (client_key_pem, client_cert_pem, ca_cert_pem).
    """
    ca_key_pem, ca_cert_pem = get_or_create_ca()
    ca_key = serialization.load_pem_private_key(ca_key_pem.encode(), password=None, backend=default_backend())
    ca_cert = x509.load_pem_x509_certificate(ca_cert_pem.encode(), default_backend())

    key = rsa.generate_private_key(65537, 2048, default_backend())
    name = x509.Name([
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Remote MikroTik"),
        x509.NameAttribute(NameOID.COMMON_NAME, client_cn),
    ])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(ca_cert.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(x509.datetime_from_timestamp(0))
        .not_valid_after(x509.datetime_from_timestamp(86400 * 365 * 10))
        .sign(ca_key, hashes.SHA256(), default_backend())
    )
    return _serialize_key(key), _serialize_cert(cert), ca_cert_pem
