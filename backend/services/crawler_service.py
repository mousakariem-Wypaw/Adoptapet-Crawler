import sys
import asyncio
import logging
import re
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, AsyncGenerator
from playwright.async_api import async_playwright, Browser, BrowserContext, Page

logger = logging.getLogger(__name__)

BASE_URL = "https://www.adoptapet.com"
SEARCH_URL = f"{BASE_URL}/shelter-search"

crawl_state = {
    "running": False, "progress": 0, "total": 0,
    "current_postal": "", "found": 0, "errors": 0,
    "logs": [], "results": [],
}

def reset_crawl_state():
    crawl_state.update({
        "running": False, "progress": 0, "total": 0,
        "current_postal": "", "found": 0, "errors": 0,
        "logs": [], "results": [],
    })

def log_crawl(msg: str, level: str = "info"):
    crawl_state["logs"].append({"level": level, "message": msg})
    if level == "error": logger.error(msg)
    else: logger.info(msg)

async def create_stealth_context(playwright):
    browser = await playwright.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--window-size=1920,1080"],
    )
    context = await browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        locale="en-US",
        timezone_id="America/New_York",
        extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
    )
    await context.add_init_script(
        "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"
        "window.chrome={runtime:{}};"
    )
    return browser, context

async def get_html(page: Page, url: str, wait_ms: int = 3000) -> Optional[str]:
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(wait_ms)
        return await page.content()
    except Exception as e:
        log_crawl(f"Fetch error {url}: {e}", "error")
        crawl_state["errors"] += 1
        return None

def extract_org_links(html: str) -> List[str]:
    soup = BeautifulSoup(html, "lxml")
    seen, links = set(), []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("/"): href = BASE_URL + href
        if "adoptapet.com" not in href: continue
        if any(p in href for p in ["/pet-adoption/", "/shelter/", "/rescue/"]):
            if href not in seen:
                seen.add(href); links.append(href)
    return links

def get_total_pages(html: str) -> int:
    soup = BeautifulSoup(html, "lxml")
    max_p = 1
    for a in soup.find_all("a", href=True):
        m = re.search(r"[?&]page=(\d+)", a["href"])
        if m: max_p = max(max_p, int(m.group(1)))
    m = re.search(r"Page\s+\d+\s+of\s+(\d+)", soup.get_text(), re.I)
    if m: max_p = max(max_p, int(m.group(1)))
    return max_p

def has_results(html: str) -> bool:
    links = extract_org_links(html)
    if links: return True
    text = BeautifulSoup(html, "lxml").get_text().lower()
    return not any(p in text for p in ["no shelters found", "no results", "0 shelters", "didn't find any"])

def parse_org(html: str, url: str) -> Optional[Dict]:
    soup = BeautifulSoup(html, "lxml")
    txt = soup.get_text()

    # Name
    name = ""
    for sel in ["h1", "h2", ".shelter-name", ".org-name"]:
        el = soup.select_one(sel)
        if el:
            name = el.get_text(strip=True)
            break
    name = re.sub(r"\s+", " ", name)
    for suffix in [" - Adopt a Pet", " | Adopt a Pet", " - AdoptAPet"]:
        name = name.replace(suffix, "")
    name = name.strip()

    # Email
    email = ""
    ea = soup.select_one("a[href^='mailto:']")
    if ea: email = ea["href"].replace("mailto:", "").split("?")[0].strip()
    if not email:
        m = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", txt)
        if m: email = m.group(0)

    # Phone
    phone = ""
    m = re.search(r"\(?\d{3}\)?[\s\.\-]\d{3}[\s\.\-]\d{4}", txt)
    if m: phone = m.group(0).strip()

    # Website
    website = ""
    for a in soup.find_all("a", href=True):
        h = a["href"]
        if not h.startswith("http"): continue
        if any(x in h for x in ["adoptapet", "facebook", "instagram", "twitter", "google"]): continue
        website = h; break

    # Social
    fb = ig = tw = ""
    for a in soup.find_all("a", href=True):
        h = a["href"]
        if "facebook.com" in h and not fb: fb = h
        elif "instagram.com" in h and not ig: ig = h
        elif ("twitter.com" in h or "x.com" in h) and not tw: tw = h

    # Location
    city = state = postal = ""
    m = re.search(r"([A-Za-z\s]{2,30}),\s*([A-Z]{2})\s+(\d{5})", txt)
    if m:
        city, state, postal = m.group(1).strip(), m.group(2), m.group(3)

    # Pets
    pets = [p.title() for p in ["dog","cat","rabbit","bird","reptile","horse"] if p in txt.lower()]

    # Type
    ptl = txt.lower()
    org_type = ("Humane Society" if "humane society" in ptl else
                "SPCA" if "spca" in ptl else
                "Rescue Group" if "rescue" in ptl else
                "Animal Shelter" if "shelter" in ptl else "Non-profit")

    # Description
    desc = ""
    for sel in [".description", ".about", ".bio", "section p", "article p"]:
        el = soup.select_one(sel)
        if el: desc = el.get_text(strip=True)[:500]; break

    if not name: return None
    return {
        "Name": name, "Email": email, "Phone": phone, "Website": website,
        "Contact Person": "", "Address": "", "City": city, "State": state,
        "Postal Code": postal, "Country": "US", "Pet Types": ", ".join(pets[:5]),
        "Organization Type": org_type, "Description": desc,
        "Facebook": fb[:150], "Instagram": ig[:150], "Twitter": tw[:150],
        "Source URL": url, "Status": "Active",
    }

async def crawl_by_postal_codes(
    postal_codes: List[str], radius: int = 25,
    require_email: bool = True, delay: float = 2.0,
) -> AsyncGenerator[Dict, None]:
    
    reset_crawl_state()
    crawl_state["running"] = True
    crawl_state["total"] = len(postal_codes)
    seen_urls: set = set()

    async with async_playwright() as pw:
        browser, ctx = await create_stealth_context(pw)
        page = await ctx.new_page()

        # Warmup
        log_crawl("🌐 Starting browser, loading adoptapet.com...")
        try:
            await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=20000)
            await page.wait_for_timeout(2500)
            log_crawl("✅ Browser session ready")
        except Exception as e:
            log_crawl(f"Warmup: {e}", "warning")

        for idx, postal in enumerate(postal_codes):
            if not crawl_state["running"]: break
            crawl_state["progress"] = idx + 1
            crawl_state["current_postal"] = postal
            log_crawl(f"📍 [{idx+1}/{len(postal_codes)}] Searching: {postal}")

            yield {"type": "progress", "progress": idx+1, "total": len(postal_codes),
                   "postal_code": postal, "found": crawl_state["found"]}

            html = await get_html(page, f"{SEARCH_URL}?postalCode={postal}&radius={radius}&page=1")
            if not html or not has_results(html):
                log_crawl(f"  No results for {postal}")
                await asyncio.sleep(delay * 0.5)
                continue

            total_pages = min(get_total_pages(html), 5)
            log_crawl(f"  {total_pages} page(s) found")

            for pg in range(1, total_pages + 1):
                if not crawl_state["running"]: break
                if pg > 1:
                    html = await get_html(page, f"{SEARCH_URL}?postalCode={postal}&radius={radius}&page={pg}")
                    if not html: break

                links = extract_org_links(html)
                log_crawl(f"  Page {pg}: {len(links)} orgs")

                for org_url in links:
                    if not crawl_state["running"]: break
                    if org_url in seen_urls: continue
                    seen_urls.add(org_url)
                    await asyncio.sleep(delay)

                    detail = await get_html(page, org_url, wait_ms=2000)
                    if not detail: continue

                    org = parse_org(detail, org_url)
                    if not org: continue
                    if require_email and not org.get("Email"):
                        log_crawl(f"  ⏭ Skip {org['Name']} — no email")
                        continue

                    crawl_state["found"] += 1
                    crawl_state["results"].append(org)
                    log_crawl(f"  ✅ {org['Name']} | {org.get('Email','no email')}", "success")
                    yield {"type": "organization", "organization": org, "found": crawl_state["found"]}

        await ctx.close()
        await browser.close()

    crawl_state["running"] = False
    yield {"type": "complete", "found": crawl_state["found"],
           "errors": crawl_state["errors"],
           "message": f"Done! Found {crawl_state['found']} organizations."}

def stop_crawl():
    crawl_state["running"] = False
    log_crawl("⛔ Stop requested")

def get_crawl_status() -> Dict:
    return {
        "running": crawl_state["running"], "progress": crawl_state["progress"],
        "total": crawl_state["total"], "current_postal": crawl_state["current_postal"],
        "found": crawl_state["found"], "errors": crawl_state["errors"],
        "recent_logs": crawl_state["logs"][-20:],
    }