from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), default="")
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    org_id: Mapped[int | None] = mapped_column(ForeignKey("organizations.id"), nullable=True)
    organization: Mapped["Organization"] = relationship("Organization", back_populates="users")


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    users: Mapped[list["User"]] = relationship("User", back_populates="organization")
    sites: Mapped[list["Site"]] = relationship("Site", back_populates="organization", cascade="all, delete-orphan")


class Site(Base):
    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    organization: Mapped["Organization"] = relationship("Organization", back_populates="sites")
    routers: Mapped[list["Router"]] = relationship("Router", back_populates="site", cascade="all, delete-orphan")


class Router(Base):
    __tablename__ = "routers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # VPN: client IP (used for both WireGuard and OpenVPN)
    wg_client_ip: Mapped[str] = mapped_column(String(32), nullable=False)  # e.g. 10.13.0.2/32

    # WireGuard peer (when vpn_backend=wireguard; empty string when OpenVPN)
    wg_private_key: Mapped[str] = mapped_column(Text, nullable=False)
    wg_public_key: Mapped[str] = mapped_column(String(64), nullable=False)

    # OpenVPN client (when vpn_backend=openvpn)
    ovpn_client_cn: Mapped[str | None] = mapped_column(String(64), nullable=True)  # e.g. router-5
    ovpn_client_crt: Mapped[str | None] = mapped_column(Text, nullable=True)
    ovpn_client_key: Mapped[str | None] = mapped_column(Text, nullable=True)

    site_id: Mapped[int] = mapped_column(ForeignKey("sites.id"), nullable=False)
    site: Mapped["Site"] = relationship("Site", back_populates="routers")
