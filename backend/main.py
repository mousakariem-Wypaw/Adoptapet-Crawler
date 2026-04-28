import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from routers import organizations, sheets, crawler, locations
from services.sheet_service import SheetService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize sheets on startup
    sheet_service = SheetService()
    sheet_service.initialize_sheets()
    logger.info("✅ Sheets initialized")
    yield
    logger.info("🛑 Server shutting down")


app = FastAPI(
    title="AdoptAPet Crawler API",
    description="API for crawling Non-profit Organizations from adoptapet.com",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(organizations.router, prefix="/api/organizations", tags=["Organizations"])
app.include_router(sheets.router, prefix="/api/sheets", tags=["Sheets"])
app.include_router(crawler.router, prefix="/api/crawler", tags=["Crawler"])
app.include_router(locations.router, prefix="/api/locations", tags=["Locations"])


@app.get("/")
async def root():
    return {"message": "AdoptAPet Crawler API is running", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "ok"}
