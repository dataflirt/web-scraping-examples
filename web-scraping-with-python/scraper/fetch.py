"""Three ways to fetch the same pages: plain calls, one session, async with a cap."""
import asyncio

import httpx
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

USER_AGENT = "python-scraper-example/1.0 (contact: you@example.com)"  # put your own contact here
TIMEOUT = 20
RETRY_STATUSES = (429, 500, 502, 503, 504)


def fetch_plain(urls):
    """A new connection for every request: requests.get() with no session."""
    pages = {}
    for url in urls:
        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
        response.raise_for_status()
        pages[url] = response.text
    return pages


def make_session():
    """One session: the connection stays open, and retries wait longer each time."""
    retry = Retry(total=3, backoff_factor=1, status_forcelist=RETRY_STATUSES)
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def fetch_session(urls, session=None):
    """One request at a time over a reused connection."""
    session = session or make_session()
    pages = {}
    for url in urls:
        response = session.get(url, timeout=TIMEOUT)
        response.raise_for_status()
        pages[url] = response.text
    return pages


async def _fetch_many(urls, limit):
    gate = asyncio.Semaphore(limit)

    async def fetch_one(client, url):
        async with gate:
            for attempt in range(1, 4):
                response = await client.get(url)
                if response.status_code in RETRY_STATUSES:
                    await asyncio.sleep(float(response.headers.get("Retry-After", 2 * attempt)))
                    continue
                response.raise_for_status()
                return url, response.text
            raise RuntimeError(f"gave up on {url}")

    async with httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT) as client:
        return dict(await asyncio.gather(*(fetch_one(client, url) for url in urls)))


def fetch_async(urls, limit=5):
    """At most `limit` requests in flight at once."""
    return asyncio.run(_fetch_many(urls, limit))
