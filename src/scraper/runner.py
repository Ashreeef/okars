import json
import logging
import time
from datetime import date
from pathlib import Path

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from .client import OuedknissClient
from .queries import DEFAULT_FILTER, SEARCH_QUERY
from .rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

RAW_DIR = Path("data/raw")


def _page_path(run_date: date, page: int) -> Path:
    day_dir = RAW_DIR / run_date.isoformat()
    day_dir.mkdir(parents=True, exist_ok=True)
    return day_dir / f"page_{page:04d}.json"


@retry(
    retry=retry_if_exception_type((httpx.HTTPStatusError, httpx.TransportError)),
    wait=wait_exponential(multiplier=2, min=4, max=60),
    stop=stop_after_attempt(5),
    reraise=True,
)
def _fetch_page(client: OuedknissClient, page: int) -> dict:
    variables = {
        "q": None,
        "filter": {**DEFAULT_FILTER, "page": page},
    }
    return client.query("SearchQuery", SEARCH_QUERY, variables)


def scrape(start_page: int = 1, max_pages: int | None = None):
    run_date = date.today()
    limiter = RateLimiter(requests_per_second=0.4)
    page = start_page
    last_page = None

    with OuedknissClient() as client:
        while True:
            if max_pages is not None and page >= start_page + max_pages:
                logger.info("Reached max_pages limit, stopping")
                break

            out_path = _page_path(run_date, page)
            if out_path.exists():
                logger.info(f"Page {page} already on disk, skipping")
                page += 1
                continue

            limiter.wait()
            page_label = f"{page}/{last_page}" if last_page else str(page)
            logger.info(f"Fetching page {page_label}...")

            try:
                data = _fetch_page(client, page)
            except Exception as exc:
                logger.error(f"Page {page} failed after retries: {exc}")
                break

            announcements = data["search"]["announcements"]
            paginator = announcements["paginatorInfo"]
            last_page = paginator["lastPage"]
            count = len(announcements["data"])

            out_path.write_text(
                json.dumps(
                    {"page": page, "scraped_at": time.time(), "data": data},
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            logger.info(f"Saved page {page}/{last_page} — {count} listings")

            if not paginator["hasMorePages"]:
                logger.info("Last page reached")
                break

            page += 1
