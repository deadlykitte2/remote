from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, Organization
from schemas import OrganizationCreate, OrganizationResponse
from auth import get_current_user

router = APIRouter(prefix="/organizations", tags=["organizations"])


def slugify(name: str) -> str:
    return "".join(c if c.isalnum() or c == "-" else "-" for c in name.lower()).strip("-") or "org"


@router.post("", response_model=OrganizationResponse)
async def create_org(
    body: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    base = slugify(body.name)
    slug = base
    n = 0
    while True:
        r = await db.execute(select(Organization).where(Organization.slug == slug))
        if r.scalar_one_or_none() is None:
            break
        n += 1
        slug = f"{base}-{n}"
    org = Organization(name=body.name, slug=slug)
    db.add(org)
    await db.flush()
    user.org_id = org.id
    await db.refresh(org)
    return org


@router.get("", response_model=list[OrganizationResponse])
async def list_orgs(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.org_id is None:
        return []
    r = await db.execute(select(Organization).where(Organization.id == user.org_id))
    org = r.scalar_one_or_none()
    return [org] if org else []
