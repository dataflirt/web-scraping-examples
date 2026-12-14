"""Scrape images and videos from the Brambleport practice store.

Brambleport (https://scraping-demo.netlify.app/) is a fictional store that
DataFlirt hosts for scraping practice. The script shows every place a page
can keep an image, then downloads one full-size photo per product:

    plain_images()       <img src>
    lazy_images()        <img data-src> behind a placeholder
    largest_from_srcset  the widest file named in a srcset
    css_backgrounds()    background-image in style attributes and stylesheets
    product_images()     every image of one product, keyed by SKU
    download_image()     save a file, check its bytes, name it, hash it
    dhash()              a perceptual hash, to spot the same picture twice
    videos()             <video> sources, posters and YouTube embed IDs

Run `python scrape_images.py` for the tour and a 12-product download.
Run `python scrape_images.py --all` to download all 120 product photos.
"""

import argparse
import csv
import hashlib
import json
import re
import time
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from PIL import Image

BASE = "https://scraping-demo.netlify.app"
# Put your own project name and contact page here.
HEADERS = {"User-Agent": "image-tutorial/1.0 (+https://dataflirt.com/blog/how-to-scrape-images-from-websites/)"}
DELAY = 1.0  # seconds between requests
OUTPUT = Path("output")
EXTENSIONS = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp", "GIF": "gif"}

session = requests.Session()
session.headers.update(HEADERS)
_last_request = 0.0


def fetch(url):
    """GET one address of the store, at most one request per DELAY seconds."""
    global _last_request
    wait = DELAY - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    response = session.get(urljoin(BASE, url), timeout=30)
    _last_request = time.monotonic()
    response.raise_for_status()
    return response


def soup_of(path):
    return BeautifulSoup(fetch(path).text, "html.parser")


# ---------- 1. plain <img src> ----------
def plain_images(path, selector="img"):
    """Every <img> on a page: absolute address plus alt text."""
    page_url = urljoin(BASE, path)
    return [{"url": urljoin(page_url, img["src"]), "alt": img.get("alt", "")}
            for img in soup_of(path).select(selector) if img.get("src")]


# ---------- 2. lazy images ----------
LAZY_ATTRIBUTES = ("data-src", "data-lazy-src", "data-original")


def real_src(img):
    """The address a lazy <img> will load, or its plain src."""
    for name in LAZY_ATTRIBUTES:
        if img.get(name):
            return img[name]
    return img.get("src")


def lazy_images(path, selector="img"):
    page_url = urljoin(BASE, path)
    return [{"url": urljoin(page_url, real_src(img)), "alt": img.get("alt", "")}
            for img in soup_of(path).select(selector) if real_src(img)]


# ---------- 3. srcset ----------
def parse_srcset(srcset):
    """'a.png 320w, b.png 640w' -> [(320.0, 'a.png'), (640.0, 'b.png')]."""
    candidates = []
    for part in srcset.split(","):
        pieces = part.split()
        if not pieces:
            continue
        size = pieces[1] if len(pieces) > 1 else "1x"
        candidates.append((float(size.rstrip("wx")), pieces[0]))
    return candidates


def largest_from_srcset(img):
    """The widest file an <img> offers: the top srcset entry, else its src."""
    srcset = img.get("srcset") or img.get("data-srcset")
    if not srcset:
        return real_src(img)
    return max(parse_srcset(srcset))[1]


# ---------- 4. CSS background images ----------
CSS_URL = re.compile(r"""url\(\s*['"]?(.*?)['"]?\s*\)""")


def css_urls(css_text, base_url):
    """Every url(...) in a piece of CSS, as absolute addresses. Skips data: URIs."""
    found = []
    for value in CSS_URL.findall(css_text):
        if value and not value.startswith("data:"):
            found.append(urljoin(base_url, value))
    return found


def css_backgrounds(path):
    """Background images from style attributes and from linked stylesheets."""
    page_url = urljoin(BASE, path)
    soup = soup_of(path)
    inline = []
    for tag in soup.select("[style*='url(']"):
        inline += css_urls(tag["style"], page_url)
    linked = []
    for link in soup.select("link[rel='stylesheet'][href]"):
        sheet_url = urljoin(page_url, link["href"])
        # A relative url() inside a stylesheet is relative to the stylesheet.
        linked += css_urls(fetch(sheet_url).text, sheet_url)
    return {"inline": inline, "stylesheet": sorted(set(linked))}


# ---------- 5. every image of one product ----------
def product_images(path):
    """One record per product page: SKU, name and every image address."""
    page_url = urljoin(BASE, path)
    soup = soup_of(path)
    article = soup.select_one("article.product")
    main = soup.select_one("img.product__image")
    ld = json.loads(soup.select_one("script#product-jsonld").string)
    return {
        "sku": article["data-sku"],
        "name": soup.select_one("h1.product__title").get_text(strip=True),
        "page": page_url,
        "alt": main.get("alt", ""),
        "src": urljoin(page_url, main["src"]),
        "largest": urljoin(page_url, largest_from_srcset(main)),
        "gallery": [urljoin(page_url, a["href"]) for a in soup.select("ul.product__thumbs a")],
        "json_ld": [urljoin(page_url, u) for u in ld.get("image", [])],
    }


def product_links(page=1):
    """Product page addresses from one catalog page."""
    soup = soup_of(f"/catalog/?page={page}")
    return [a["href"] for a in soup.select("#product-list a.product-card__link")]


# ---------- 6. download, check, name, hash ----------
def dhash(image, size=8):
    """Difference hash: a 64-bit fingerprint of what a picture looks like."""
    small = image.convert("L").resize((size + 1, size), Image.LANCZOS)
    pixels = small.tobytes()                # one byte per grey pixel
    bits = 0
    for row in range(size):
        for col in range(size):
            left = pixels[row * (size + 1) + col]
            right = pixels[row * (size + 1) + col + 1]
            bits = (bits << 1) | (left > right)
    return f"{bits:016x}"


def hamming(hash_a, hash_b):
    """How many of the 64 bits differ between two dhash values."""
    return bin(int(hash_a, 16) ^ int(hash_b, 16)).count("1")


def download_image(url, stem, folder=OUTPUT / "images"):
    """Save one image as <stem>.<real extension>. Returns a manifest row."""
    response = fetch(url)
    data = response.content
    content_type = response.headers.get("Content-Type", "")
    row = {"url": url, "content_type": content_type, "bytes": len(data),
           "sha256": hashlib.sha256(data).hexdigest()}
    if "svg" in content_type or data.lstrip()[:5] in (b"<?xml", b"<svg "):
        # SVG is text, not pixels: Pillow cannot open it and it has no fixed size.
        row.update(format="SVG", width="", height="", dhash="", extension="svg")
    else:
        image = Image.open(BytesIO(data))       # raises if the bytes are not an image
        row.update(format=image.format, width=image.width, height=image.height,
                   dhash=dhash(image), extension=EXTENSIONS.get(image.format, "bin"))
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{stem}.{row['extension']}"
    target.write_bytes(data)
    row["file"] = str(target)
    return row


def download_products(paths):
    """One full-size photo per product, named by SKU, plus a manifest CSV."""
    rows = []
    for path in paths:
        product = product_images(path)
        row = download_image(product["largest"], product["sku"].lower())
        row.update(sku=product["sku"], name=product["name"], alt=product["alt"], page=product["page"])
        rows.append(row)
    fields = ["sku", "name", "file", "format", "width", "height", "bytes", "sha256", "dhash", "alt", "url", "page", "content_type"]
    OUTPUT.mkdir(exist_ok=True)
    with open(OUTPUT / "manifest.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return rows


# ---------- 7. videos ----------
YOUTUBE_ID = re.compile(r"youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{11})")


def videos(path):
    """Native <video> files and YouTube embeds on one page. Nothing is downloaded."""
    page_url = urljoin(BASE, path)
    soup = soup_of(path)
    native = []
    for video in soup.select("video"):
        native.append({
            "poster": urljoin(page_url, video["poster"]) if video.get("poster") else None,
            "width": video.get("width"), "height": video.get("height"),
            "sources": [{"url": urljoin(page_url, s["src"]), "type": s.get("type")}
                        for s in video.select("source[src]")] or
                       ([{"url": urljoin(page_url, video["src"]), "type": None}] if video.get("src") else []),
        })
    embeds = []
    for frame in soup.select("iframe[src]"):
        match = YOUTUBE_ID.search(frame["src"])
        if match:
            caption = frame.find_parent("figure").find("figcaption") if frame.find_parent("figure") else None
            embeds.append({"video_id": match.group(1), "title": frame.get("title", ""),
                           "caption": caption.get_text(strip=True) if caption else "", "page": page_url})
    return {"native": native, "youtube": embeds}


def head_size(url):
    """Size and type of a file from a HEAD request, without downloading it."""
    response = session.head(url, timeout=30, allow_redirects=True)
    return response.headers.get("Content-Type"), response.headers.get("Content-Length")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="download all 120 product photos")
    args = parser.parse_args()

    print("== 1. plain <img> on /catalog/")
    plain = plain_images("/catalog/", "#product-list img")
    print(len(plain), "images,", len({i["url"] for i in plain}), "unique")
    print(plain[0])

    print("== 2. lazy images on /c/laptops/")
    naive = plain_images("/c/laptops/", "#product-list img")
    print("src only:", len(naive), "images,", len({i["url"] for i in naive}), "unique ->", naive[0]["url"])
    lazy = lazy_images("/c/laptops/", "#product-list img")
    print("data-src:", len(lazy), "images,", len({i["url"] for i in lazy}), "unique ->", lazy[0]["url"])

    print("== 3. srcset on a product page")
    soup = soup_of("/product/orvane-go-14/")
    img = soup.select_one("img.product__image")
    print("src:    ", img["src"])
    print("srcset: ", parse_srcset(img["srcset"]))
    print("largest:", largest_from_srcset(img))

    print("== 4. CSS backgrounds on the home page")
    backgrounds = css_backgrounds("/")
    print(len(backgrounds["inline"]), "inline:", backgrounds["inline"][:2])
    print(len(backgrounds["stylesheet"]), "from stylesheets:", backgrounds["stylesheet"])

    print("== 5. every image of one product")
    product = product_images("/product/orvane-go-14/")
    print(json.dumps(product, indent=2))

    print("== 6. download")
    paths = []
    for page in range(1, 11 if args.all else 2):
        paths += product_links(page)
    rows = download_products(paths)
    total = sum(r["bytes"] for r in rows)
    print(len(rows), "files,", f"{total / 1024:.0f} KB,", len({r["sha256"] for r in rows}), "unique by SHA-256,",
          len({r["dhash"] for r in rows}), "unique by dhash")
    seen = {}
    for r in rows:
        if r["sha256"] in seen:
            print("same bytes:", seen[r["sha256"]], "and", r["sku"])
        seen.setdefault(r["sha256"], r["sku"])
    first = rows[0]
    print({k: first[k] for k in ("sku", "file", "format", "width", "height", "bytes", "content_type")})
    print("sizes:", sorted({(r["width"], r["height"]) for r in rows}))

    print("== 6b. the same picture twice")
    small = download_image(product["src"], "bp-lap-001-640", OUTPUT / "check")
    scene = download_image(product["gallery"][2], "bp-lap-001-scene", OUTPUT / "check")
    tile = download_image(urljoin(BASE, "/images/categories/laptops.svg"), "tile-laptops", OUTPUT / "check")
    other = download_image(urljoin(BASE, "/images/products/png/bp-lap-002-960.png"), "bp-lap-002-960", OUTPUT / "check")
    print("960 vs 640 of one photo: sha equal", first["sha256"] == small["sha256"], "| dhash distance", hamming(first["dhash"], small["dhash"]))
    print("two different laptops:    dhash distance", hamming(first["dhash"], other["dhash"]))
    print("category tile vs product scene (SVG): sha equal", scene["sha256"] == tile["sha256"], "| format", scene["format"], scene["width"] or "no pixel size")

    print("== 7. videos on /videos/")
    found = videos("/videos/")
    print(json.dumps(found, indent=2))
    for source in found["native"][0]["sources"]:
        print(source["url"].rsplit("/", 1)[1], head_size(source["url"]))


if __name__ == "__main__":
    main()
