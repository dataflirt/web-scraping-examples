"""2. The same HTML through three parsers: what each builds, and how long each takes."""
import time

from bs4 import BeautifulSoup

from common import fetch

PARSERS = ["html.parser", "lxml", "html5lib"]

# Broken on purpose: unclosed <td> and <b>, a stray </p>, no <html> or <body>.
BROKEN = "<table><tr><td>Orvane Go 14<td><b>$628.00</table></p><li>Silver"

print("broken input:", BROKEN)
for parser in PARSERS:
    soup = BeautifulSoup(BROKEN, parser)
    print(parser, [td.get_text() for td in soup.find_all("td")])

print("\nthe tree each parser built:")
for parser in PARSERS:
    print(f"{parser}:\n  {BeautifulSoup(BROKEN, parser)}")

# A real, valid page: every parser should agree. Time 100 parses of it.
html = fetch("/catalog/")
print("\ncatalog page,", len(html), "characters, 100 parses each")
for parser in PARSERS:
    started = time.perf_counter()
    for _ in range(100):
        soup = BeautifulSoup(html, parser)
    seconds = time.perf_counter() - started
    print(f"  {parser:<12} {seconds:5.2f} s | product cards found: {len(soup.select('article.product-card'))}")
