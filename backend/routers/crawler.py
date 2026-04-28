from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import json

from services.crawler_service import crawl_by_postal_codes, stop_crawl, get_crawl_status, crawl_state
from services.sheet_service import SheetService

router = APIRouter()
sheet = SheetService()


class CrawlRequest(BaseModel):
    postal_codes: List[str]
    radius: int = 25
    require_email: bool = True
    delay: float = 1.5


class QuickCrawlRequest(BaseModel):
    state_code: Optional[str] = None
    postal_codes: Optional[List[str]] = None
    radius: int = 25
    require_email: bool = True
    max_postal_codes: int = 20


@router.get("/status")
async def status():
    return get_crawl_status()


@router.post("/stop")
async def stop():
    stop_crawl()
    return {"message": "Stop signal sent"}


@router.post("/start-stream")
async def start_stream(req: CrawlRequest):
    """SSE endpoint - streams crawl results in real time"""
    postal_codes = req.postal_codes[:100]  # safety cap

    async def event_generator():
        saved_count = 0
        buffer: list = []

        async for event in crawl_by_postal_codes(
            postal_codes,
            radius=req.radius,
            require_email=req.require_email,
            delay=req.delay,
        ):
            yield f"data: {json.dumps(event)}\n\n"

            if event.get("type") == "organization":
                buffer.append(event["organization"])
                # Save in batches of 10
                if len(buffer) >= 10:
                    saved_count += sheet.add_organizations_bulk(buffer)
                    buffer = []

            await asyncio.sleep(0)

        # Save remaining
        if buffer:
            saved_count += sheet.add_organizations_bulk(buffer)

        yield f"data: {json.dumps({'type': 'saved', 'count': saved_count})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/quick-start")
async def quick_start(req: QuickCrawlRequest, background_tasks: BackgroundTasks):
    """Start crawl in background by state or postal codes"""
    if crawl_state["running"]:
        return {"error": "Crawl already running"}

    postal_codes = []
    if req.postal_codes:
        postal_codes = req.postal_codes[: req.max_postal_codes]
    elif req.state_code:
        postal_codes = sheet.get_postal_codes_by_state(req.state_code)[: req.max_postal_codes]

    if not postal_codes:
        return {"error": "No postal codes provided"}

    async def run():
        saved = []
        async for event in crawl_by_postal_codes(
            postal_codes, radius=req.radius, require_email=req.require_email
        ):
            if event.get("type") == "organization":
                saved.append(event["organization"])
        if saved:
            sheet.add_organizations_bulk(saved)

    background_tasks.add_task(run)
    return {"message": f"Crawl started for {len(postal_codes)} postal codes", "postal_codes": postal_codes}
