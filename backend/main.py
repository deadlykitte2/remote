import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from config import get_settings
from database import engine, AsyncSessionLocal, Base, get_db
from models import User
from auth import hash_password
from routers import auth_router, organizations_router, sites_router, routers_router

settings = get_settings()

# Default test login (only created if no users exist)
DEFAULT_ADMIN_EMAIL = "admin@localhost"
DEFAULT_ADMIN_PASSWORD = "admin"


def _init_vpn_config() -> None:
    """Run in thread so startup is not blocked (e.g. OpenVPN dhparam can take minutes)."""
    try:
        if settings.vpn_backend == "openvpn":
            from ovpn_pki import get_or_create_ca, get_or_create_server_cert
            from ovpn_config import write_ovpn_server_config
            get_or_create_ca()
            get_or_create_server_cert()
            write_ovpn_server_config([])
        else:
            from services.server_keys import get_or_create_server_keys
            from wg_config import write_wg_config
            priv, pub = get_or_create_server_keys()
            write_wg_config(priv, pub, [])
    except Exception:
        pass  # non-fatal


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Seed default admin user if no users exist (for testing / first deploy)
    try:
        async with AsyncSessionLocal() as db:
            r = await db.execute(select(User).limit(1))
            if r.scalar_one_or_none() is None:
                admin = User(
                    email=DEFAULT_ADMIN_EMAIL,
                    hashed_password=hash_password(DEFAULT_ADMIN_PASSWORD),
                    full_name="Admin",
                )
                db.add(admin)
                await db.commit()
    except Exception:
        pass  # don't block startup if seed fails (e.g. DB locked)
    # VPN config can be slow (OpenVPN dhparam); run in thread so server starts immediately
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, _init_vpn_config)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="Remote MikroTik management over OpenVPN or WireGuard. Deploy on Ubuntu/Debian VPS.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(organizations_router, prefix=settings.api_prefix)
app.include_router(sites_router, prefix=settings.api_prefix)
app.include_router(routers_router, prefix=settings.api_prefix)


@app.get("/")
async def root():
    return {"app": settings.app_name, "docs": "/docs", "api": settings.api_prefix}


@app.get("/health")
async def health():
    return {"status": "ok"}
