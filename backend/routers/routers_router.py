from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from database import get_db
from models import User, Organization, Site, Router
from schemas import RouterCreate, RouterResponse, RouterScriptResponse
from auth import get_current_user
from wireguard_utils import generate_wireguard_keypair
from wg_config import get_next_client_ip, write_wg_config
from services.server_keys import get_or_create_server_keys
from services.script_generator import (
    generate_wireguard_script,
    generate_openvpn_script,
    get_winbox_hint,
    get_ssh_hint,
)
from ovpn_pki import get_or_create_ca, generate_client_cert
from ovpn_config import get_next_client_ip as get_next_ovpn_client_ip, write_ovpn_server_config

router = APIRouter(prefix="/routers", tags=["routers"])
settings = get_settings()


async def require_org_and_site(db: AsyncSession, user: User, site_id: int) -> Site:
    if user.org_id is None:
        raise HTTPException(status_code=400, detail="Create an organization first")
    r = await db.execute(select(Site).where(Site.id == site_id, Site.org_id == user.org_id))
    site = r.scalar_one_or_none()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")
    return site


@router.post("", response_model=RouterResponse)
async def create_router(
    body: RouterCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    site = await require_org_and_site(db, user, body.site_id)
    r = await db.execute(select(Router.wg_client_ip))
    existing = [row[0] for row in r.all()]

    if settings.vpn_backend == "openvpn":
        client_ip = get_next_ovpn_client_ip(existing)
        router = Router(
            name=body.name,
            notes=body.notes or "",
            site_id=body.site_id,
            wg_client_ip=client_ip,
            wg_private_key="",
            wg_public_key="",
        )
        db.add(router)
        await db.flush()
        client_cn = f"router-{router.id}"
        client_key_pem, client_crt_pem, _ = generate_client_cert(client_cn)
        router.ovpn_client_cn = client_cn
        router.ovpn_client_crt = client_crt_pem
        router.ovpn_client_key = client_key_pem
        await db.flush()
        all_routers = (await db.execute(select(Router).where(Router.ovpn_client_cn.isnot(None)))).scalars().all()
        peers = [(r.ovpn_client_cn, r.wg_client_ip) for r in all_routers]
        write_ovpn_server_config(peers)
    else:
        client_ip = get_next_client_ip(existing)
        private_key, public_key = generate_wireguard_keypair()
        router = Router(
            name=body.name,
            notes=body.notes or "",
            site_id=body.site_id,
            wg_private_key=private_key,
            wg_public_key=public_key,
            wg_client_ip=client_ip,
        )
        db.add(router)
        await db.flush()
        all_routers = (await db.execute(select(Router))).scalars().all()
        server_priv, server_pub = get_or_create_server_keys()
        peers = [(r.wg_public_key, r.wg_client_ip) for r in all_routers]
        write_wg_config(server_priv, server_pub, peers)
    await db.refresh(router)
    return router


@router.get("", response_model=list[RouterResponse])
async def list_routers(
    site_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.org_id is None:
        return []
    q = select(Router).join(Site).where(Site.org_id == user.org_id)
    if site_id is not None:
        q = q.where(Router.site_id == site_id)
    r = await db.execute(q)
    return list(r.scalars().all())


@router.get("/{router_id}/script", response_model=RouterScriptResponse)
async def get_router_script(
    router_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = select(Router).join(Site).where(Router.id == router_id, Site.org_id == user.org_id)
    result = await db.execute(q)
    router = result.scalar_one_or_none()
    if not router:
        raise HTTPException(status_code=404, detail="Router not found")

    if settings.vpn_backend == "openvpn":
        if not router.ovpn_client_cn or not router.ovpn_client_crt or not router.ovpn_client_key:
            raise HTTPException(status_code=400, detail="Router has no OpenVPN credentials")
        _, ca_cert_pem = get_or_create_ca()
        script = generate_openvpn_script(
            client_cn=router.ovpn_client_cn,
            client_crt_pem=router.ovpn_client_crt,
            client_key_pem=router.ovpn_client_key,
            ca_crt_pem=ca_cert_pem,
            client_ip=router.wg_client_ip,
            server_endpoint=settings.ovpn_endpoint_host,
            server_port=settings.ovpn_server_port,
        )
    else:
        server_priv, server_pub = get_or_create_server_keys()
        script = generate_wireguard_script(
            client_private_key=router.wg_private_key or "",
            client_ip=router.wg_client_ip,
            server_public_key=server_pub,
            server_endpoint=settings.wg_endpoint_host,
            server_port=settings.wg_server_port,
        )
    return RouterScriptResponse(
        router_id=router.id,
        script=script,
        winbox_hint=get_winbox_hint(router.wg_client_ip),
        ssh_hint=get_ssh_hint(router.wg_client_ip),
    )
