from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from services.sheet_service import SheetService

router = APIRouter()
sheet = SheetService()


class OrgCreate(BaseModel):
    Name: str
    Email: Optional[str] = ""
    Phone: Optional[str] = ""
    Website: Optional[str] = ""
    Contact_Person: Optional[str] = ""
    Address: Optional[str] = ""
    City: Optional[str] = ""
    State: Optional[str] = ""
    Postal_Code: Optional[str] = ""
    Country: Optional[str] = "US"
    Pet_Types: Optional[str] = ""
    Organization_Type: Optional[str] = ""
    Description: Optional[str] = ""
    Facebook: Optional[str] = ""
    Instagram: Optional[str] = ""
    Twitter: Optional[str] = ""
    Source_URL: Optional[str] = ""
    Status: Optional[str] = "Active"
    Notes: Optional[str] = ""


@router.get("/")
async def get_all(
    search: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    has_email: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
):
    orgs = sheet.get_all_organizations()
    if search:
        s = search.lower()
        orgs = [o for o in orgs if s in str(o.get("Name","")).lower()
                or s in str(o.get("City","")).lower()
                or s in str(o.get("Email","")).lower()]
    if state:
        orgs = [o for o in orgs if str(o.get("State","")).upper() == state.upper()]
    if has_email is not None:
        if has_email:
            orgs = [o for o in orgs if o.get("Email")]
        else:
            orgs = [o for o in orgs if not o.get("Email")]

    total = len(orgs)
    start = (page - 1) * limit
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
        "data": orgs[start:start + limit],
    }


@router.get("/{org_id}")
async def get_one(org_id: int):
    org = sheet.get_organization_by_id(org_id)
    if not org:
        raise HTTPException(404, "Organization not found")
    return org


@router.post("/", status_code=201)
async def create(org: OrgCreate):
    data = {k.replace("_", " "): v for k, v in org.dict().items()}
    return sheet.add_organization(data)


@router.put("/{org_id}")
async def update(org_id: int, org: OrgCreate):
    data = {k.replace("_", " "): v for k, v in org.dict().items()}
    updated = sheet.update_organization(org_id, data)
    if not updated:
        raise HTTPException(404, "Organization not found")
    return updated


@router.delete("/{org_id}")
async def delete(org_id: int):
    ok = sheet.delete_organization(org_id)
    if not ok:
        raise HTTPException(404, "Organization not found")
    return {"message": "Deleted successfully"}
