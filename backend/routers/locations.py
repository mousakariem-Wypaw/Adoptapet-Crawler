from fastapi import APIRouter, Query
from typing import Optional
from services.sheet_service import SheetService

router = APIRouter()
sheet = SheetService()


@router.get("/states")
async def get_states():
    return sheet.get_states()


@router.get("/postal-codes")
async def get_postal_codes(state: Optional[str] = Query(None)):
    if state:
        return sheet.get_postal_codes_by_state(state)
    locs = sheet.get_all_locations()
    return list({str(l["Postal Code"]) for l in locs if l.get("Postal Code")})


@router.get("/all")
async def get_all(
    state: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=500),
):
    locs = sheet.get_all_locations()
    if state:
        locs = [l for l in locs if str(l.get("State Code", "")).upper() == state.upper()]
    total = len(locs)
    start = (page - 1) * limit
    return {
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit,
        "data": locs[start:start + limit],
    }
