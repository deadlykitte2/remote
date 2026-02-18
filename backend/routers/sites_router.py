from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, Organization, Site
from schemas import SiteCreate, SiteResponse
from auth import get_current_user

router = APIRouter(prefix="/sites", tags=["sites"])


async def require_org(db: AsyncSession, user: User) -> Organization:
    if user.org_id is None:
        raise HTTPException(status_code=400, detail="Create an organization first")
    r = await db.execute(select(Organization).where(Organization.id == user.org_id))
    org = r.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.post("", response_model=SiteResponse)
async def create_site(
    body: SiteCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    org = await require_org(db, user)
    site = Site(name=body.name, notes=body.notes or "", org_id=org.id)
    db.add(site)
    await db.flush()
    await db.refresh(site)
    return site


@router.get("", response_model=list[SiteResponse])
async def list_sites(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    org = await require_org(db, user)
    r = await db.execute(select(Site).where(Site.org_id == org.id))
    return list(r.scalars().all())
