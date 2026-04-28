from fastapi import APIRouter
from fastapi.responses import FileResponse
import os
from services.sheet_service import SheetService, ORGANIZATIONS_FILE, LOCATIONS_FILE

router = APIRouter()
sheet = SheetService()


@router.get("/download/organizations")
async def download_organizations():
    if not os.path.exists(ORGANIZATIONS_FILE):
        return {"error": "File not found"}
    return FileResponse(
        ORGANIZATIONS_FILE,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="NonProfit_Organizations.xlsx",
    )


@router.get("/download/locations")
async def download_locations():
    if not os.path.exists(LOCATIONS_FILE):
        return {"error": "File not found"}
    return FileResponse(
        LOCATIONS_FILE,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="US_States_Cities_PostalCodes.xlsx",
    )


@router.get("/stats")
async def stats():
    orgs = sheet.get_all_organizations()
    locs = sheet.get_all_locations()
    with_email = [o for o in orgs if o.get("Email")]
    states = {}
    for o in orgs:
        s = o.get("State", "Unknown") or "Unknown"
        states[s] = states.get(s, 0) + 1

    return {
        "total_organizations": len(orgs),
        "with_email": len(with_email),
        "without_email": len(orgs) - len(with_email),
        "total_locations": len(locs),
        "by_state": dict(sorted(states.items(), key=lambda x: -x[1])[:10]),
    }
