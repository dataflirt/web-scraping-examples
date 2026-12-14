"""Crawl one website politely: robots.txt, sitemap seeds, link following,
URL normalisation, a delay between requests and conditional re-fetching.

Usage:
    python crawl.py https://docs.python.org/3/ --max-pages 25
"""
import argparse
import hashlib
import json
import time
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path
from urllib.parse import parse_qsl, urldefrag, urlencode, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

# Say who you are. Put a real contact address here before you run it.
USER_AGENT = "example-crawler/0.1 (+mailto:you@example.com)"
DEFAULT_DELAY = 1.0          # seconds between requests when robots.txt sets none
MAX_DEPTH = 6                # clicks from the start URL
MAX_URL_LENGTH = 200         # longer URLs are usually a trap
KEEP_PARAMS = {"page"}       # query parameters that change the content
SKIP_EXTENSIONS = (".pdf", ".zip", ".png", ".jpg", ".jpeg", ".gif", ".svg",
                   ".css", ".js", ".ico", ".xml", ".json", ".epub", ".bz2")

OUT = Path("crawl-output")
PAGES = OUT / "pages"
STATE = OUT / "state.json"   # url -> etag, last_modified, sha256, file
LOG = OUT / "crawl.jsonl"    # one line per request


def normalize(url, base=None):
    """Return one spelling for every URL that leads to the same page."""
    if base:
        url = urljoin(base, url)
    url, _fragment = urldefrag(url)
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        return None
    host = (parts.hostname or "").lower()
    if parts.port and parts.port not in (80, 443):
        host += f":{parts.port}"
    path = parts.path or "/"
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    query = sorted((k, v) for k, v in parse_qsl(parts.query) if k in KEEP_PARAMS)
    return urlunsplit((parts.scheme, host, path, urlencode(query), ""))


def in_scope(url, start):
    """Same host, under the start path, and a page worth fetching."""
    u, s = urlsplit(url), urlsplit(start)
    return (
        u.netloc == s.netloc
        and u.path.startswith(s.path)
        and not u.path.lower().endswith(SKIP_EXTENSIONS)
        and len(url) <= MAX_URL_LENGTH
    )


def read_robots(start, session):
    """Fetch robots.txt once. A server error means: do not crawl."""
    robots_url = urljoin(start, "/robots.txt")
    parser = RobotFileParser(robots_url)
    response = session.get(robots_url, timeout=20)
    if response.status_code >= 500:
        parser.disallow_all = True
    elif response.status_code >= 400:
        parser.allow_all = True
    else:
        # robotparser ends a group at a blank line, so rules after one are lost.
        parser.parse([line for line in response.text.splitlines() if line.strip()])
    return parser


def sitemap_urls(sitemap_url, session, limit=50000):
    """Yield page URLs from a sitemap or a sitemap index."""
    response = session.get(sitemap_url, timeout=20)
    if response.status_code != 200:
        return
    root = ET.fromstring(response.content)
    is_index = root.tag.endswith("sitemapindex")
    for loc in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
        if is_index:
            yield from sitemap_urls(loc.text.strip(), session, limit)
        else:
            yield loc.text.strip()


def fetch(url, session, known):
    """GET a page. Send the saved validators so an unchanged page costs a 304."""
    headers = {}
    if known.get("etag"):
        headers["If-None-Match"] = known["etag"]
    elif known.get("last_modified"):
        headers["If-Modified-Since"] = known["last_modified"]
    for attempt in range(3):
        response = session.get(url, headers=headers, timeout=20)
        if response.status_code not in (429, 503):
            return response
        retry_after = response.headers.get("Retry-After", "")
        wait = int(retry_after) if retry_after.isdigit() else 30 * (attempt + 1)
        print(f"  {response.status_code}: waiting {wait}s")
        time.sleep(wait)
    return response


def extract_links(html, base):
    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a", href=True):
        if "nofollow" in (a.get("rel") or []):
            continue
        url = normalize(a["href"], base)
        if url:
            yield url


def crawl(start, max_pages):
    PAGES.mkdir(parents=True, exist_ok=True)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    robots = read_robots(start, session)
    delay = robots.crawl_delay(USER_AGENT) or DEFAULT_DELAY

    start = normalize(start)
    frontier = deque([(start, 0)])          # URLs waiting, with their depth
    seen = {start}                          # every URL ever queued
    from_sitemap = set()
    for sitemap in robots.site_maps() or []:
        for loc in sitemap_urls(sitemap, session):
            url = normalize(loc)
            if url and in_scope(url, start):
                from_sitemap.add(url)
                if url not in seen:
                    seen.add(url)
                    frontier.append((url, 1))

    counts = {"fetched": 0, "unchanged": 0, "blocked_by_robots": 0, "errors": 0}
    requests_made = 0
    with LOG.open("a") as log:
        while frontier and requests_made < max_pages:
            url, depth = frontier.popleft()
            if not robots.can_fetch(USER_AGENT, url):
                counts["blocked_by_robots"] += 1
                continue

            known = state.get(url, {})
            time.sleep(delay)
            try:
                response = fetch(url, session, known)
            except requests.RequestException as error:
                counts["errors"] += 1
                log.write(json.dumps({"url": url, "error": str(error)}) + "\n")
                continue
            requests_made += 1

            row = {"url": url, "status": response.status_code, "depth": depth,
                   "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            if response.status_code == 304:
                counts["unchanged"] += 1
                html = (PAGES / known["file"]).read_text(encoding="utf-8")
            elif response.status_code == 200 and "html" in response.headers.get("Content-Type", ""):
                counts["fetched"] += 1
                html = response.text
                digest = hashlib.sha256(response.content).hexdigest()
                name = hashlib.sha1(url.encode()).hexdigest() + ".html"
                (PAGES / name).write_text(html, encoding="utf-8")
                state[url] = {"etag": response.headers.get("ETag"),
                              "last_modified": response.headers.get("Last-Modified"),
                              "sha256": digest, "file": name}
                row["sha256"] = digest
            else:
                counts["errors"] += 1
                log.write(json.dumps(row) + "\n")
                continue

            new_links = 0
            if depth < MAX_DEPTH:
                # Links are resolved against the final URL, after redirects.
                for link in extract_links(html, response.url):
                    if link not in seen and in_scope(link, start):
                        seen.add(link)
                        frontier.append((link, depth + 1))
                        new_links += 1
            row["new_links"] = new_links
            log.write(json.dumps(row) + "\n")
            print(f"{response.status_code} d{depth} +{new_links:<3} {url}")

    STATE.write_text(json.dumps(state, indent=1))
    reached = set(state)
    print("\nRequests:", requests_made, counts)
    print("URLs discovered:", len(seen), "| still waiting:", len(frontier))
    print("Sitemap URLs in scope:", len(from_sitemap),
          "| not fetched yet:", len(from_sitemap - reached))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    cli.add_argument("start", help="start URL; the crawl stays under its path")
    cli.add_argument("--max-pages", type=int, default=25)
    args = cli.parse_args()
    crawl(args.start, args.max_pages)
