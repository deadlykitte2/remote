from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str = ""


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    org_id: int | None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class OrganizationCreate(BaseModel):
    name: str


class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    created_at: datetime

    class Config:
        from_attributes = True


class SiteCreate(BaseModel):
    name: str
    notes: str = ""


class SiteResponse(BaseModel):
    id: int
    name: str
    notes: str
    org_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class RouterCreate(BaseModel):
    name: str
    site_id: int
    notes: str = ""


class RouterResponse(BaseModel):
    id: int
    name: str
    notes: str
    site_id: int
    wg_client_ip: str
    last_seen_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class RouterScriptResponse(BaseModel):
    router_id: int
    script: str
    winbox_hint: str
    ssh_hint: str
