"""Scrape five kinds of table from the Brambleport practice store.

Brambleport (https://scraping-demo.netlify.app/) is a fictional store that
DataFlirt hosts for scraping practice. Each function below handles one table
form and returns a pandas DataFrame:

    plain_table()        a <table> with one header row
    plain_table_keyed()  the same table, keeping each row's SKU and link
    merged_table()       a <table> with rowspan, colspan and a footer row
    spec_table()         a two-column <table> with no header row
    spec_tables()        the same, across several product pages
    div_grid()           a "table" built from <div> elements
    js_table()           a table that JavaScript draws from a JSON file
    js_table_rendered()  the same table, read from a real browser

Run `python scrape_tables.py` to scrape all of them into ./output/.
"""

import argparse
import re
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "https://scraping-demo.netlify.app"
# Put your own project name and contact page here.
HEADERS = {"User-Agent": "table-tutorial/1.0 (+https://dataflirt.com/blog/how-to-scrape-tables-from-websites/)"}
DELAY = 1.0  # seconds between requests
OUTPUT = Path("output")

_last_request = 0.0


def fetch(path):
    """GET one page of the store, at most one request per DELAY seconds."""
    global _last_request
    wait = DELAY - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    response = requests.get(BASE + path, headers=HEADERS, timeout=30)
    _last_request = time.monotonic()
    response.raise_for_status()
    return response


def plain_table():
    """A <table> with <thead> and <tbody>: pandas reads it in one call."""
    html = fetch("/compare/laptops/").text
    tables = pd.read_html(StringIO(html), attrs={"id": "laptop-compare"}, flavor="lxml")
    return tables[0]


def plain_table_keyed():
    """The same table with BeautifulSoup, keeping what pandas drops.

    read_html() returns cell text only. The SKU sits in each row's data-sku
    attribute and the product URL in the first cell's link.
    """
    soup = BeautifulSoup(fetch("/compare/laptops/").text, "lxml")
    table = soup.select_one("table#laptop-compare")
    headers = [th.get_text(strip=True) for th in table.select("thead th")]
    records = []
    for tr in table.select("tbody tr"):
        cells = [td.get_text(strip=True) for td in tr.find_all("td")]
        record = {"SKU": tr["data-sku"], "URL": BASE + tr.a["href"]}
        record.update(zip(headers, cells))
        records.append(record)
    return pd.DataFrame(records)


def merged_table():
    """rowspan, colspan and a footer row.

    pandas repeats a spanned cell into every row and column it covers. The
    two header rows arrive as a two-level column index, and the <tfoot> row
    arrives as a data row.
    """
    html = fetch("/compare/monitors/").text
    df = pd.read_html(StringIO(html), attrs={"id": "monitor-compare"}, flavor="lxml")[0]
    # ("Display", "Size") -> "Display Size"; ("Brand", "Brand") -> "Brand"
    df.columns = [top if top == sub else f"{top} {sub}" for top, sub in df.columns]
    # The footer row repeats one value across every column.
    is_footer = df.nunique(axis=1) <= 2
    return df[~is_footer].reset_index(drop=True)


def spec_table(slug="orvane-go-14"):
    """A two-column table with no header row: turn it into one wide record."""
    html = fetch(f"/product/{slug}/").text
    pairs = pd.read_html(StringIO(html), attrs={"id": "specs"}, header=None, flavor="lxml")[0]
    pairs.columns = ["Spec", "Value"]
    record = pairs.set_index("Spec")["Value"].to_dict()
    return pd.DataFrame([{"Product": slug, **record}])


def spec_tables(slugs):
    """One spec table per product page, stacked into one table.
    Pages with different specs leave empty cells where a spec is missing."""
    return pd.concat([spec_table(slug) for slug in slugs], ignore_index=True)


def div_grid():
    """A grid of <div> elements. There is no <table> tag, so read_html()
    finds nothing; select the rows and cells with CSS selectors instead."""
    soup = BeautifulSoup(fetch("/compare/keyboards/").text, "lxml")
    grid = soup.select_one("#keyboard-compare")
    headers = [c.get_text(strip=True) for c in grid.select(".grid-table__row--head .grid-table__cell")]
    records = []
    for row in grid.select(".grid-table__row[data-sku]"):
        cells = [c.get_text(strip=True) for c in row.select(".grid-table__cell")]
        records.append({"SKU": row["data-sku"], **dict(zip(headers, cells))})
    return pd.DataFrame(records)


def js_table():
    """A table drawn by JavaScript. The page's HTML holds an empty <div>
    whose data-source attribute names the JSON file the script loads.
    Request that file and skip the browser."""
    soup = BeautifulSoup(fetch("/compare/mice/").text, "lxml")
    source = soup.select_one("#mice-compare")["data-source"]
    data = fetch(source).json()
    df = pd.DataFrame(data["rows"])
    labels = {col["key"]: col["label"] for col in data["columns"]}
    return df.rename(columns=labels)


def js_table_rendered():
    """The same table through a real browser, for pages with no JSON to call.

    Needs `pip install playwright` and Google Chrome. Waits for the store's
    "loaded" flag, then hands the rendered HTML to pandas.
    """
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(user_agent=HEADERS["User-Agent"])
        page.goto(BASE + "/compare/mice/")
        page.wait_for_selector('#mice-compare[data-loaded="true"]')
        html = page.content()
        browser.close()
    return pd.read_html(StringIO(html), attrs={"id": "mice-table"}, flavor="lxml")[0]


def number(text):
    """'$1,219.00' -> 1219.0, '1.85 kg' -> 1.85, '14"' -> 14.0"""
    match = re.search(r"-?\d[\d,]*\.?\d*", str(text))
    return float(match.group().replace(",", "")) if match else None


def clean_laptops(df):
    """Text cells to numbers, so the table sorts and sums."""
    out = df.copy()
    out["Price"] = out["Price"].map(number)
    out["Memory GB"] = out.pop("Memory").map(number).astype(int)
    out["Weight kg"] = out.pop("Weight").map(number)
    out["Screen in"] = out.pop("Screen size").map(number)
    out["Refresh Hz"] = out.pop("Refresh rate").map(number).astype(int)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--browser", action="store_true", help="also read the JavaScript table through Chrome")
    args = parser.parse_args()

    jobs = {
        "laptops": plain_table,
        "laptops_keyed": plain_table_keyed,
        "monitors": merged_table,
        "specs": lambda: spec_tables(["orvane-go-14", "kestrow-view-24", "vantelo-glide"]),
        "keyboards": div_grid,
        "mice": js_table,
    }
    if args.browser:
        jobs["mice_rendered"] = js_table_rendered

    OUTPUT.mkdir(exist_ok=True)
    frames = {}
    for name, job in jobs.items():
        df = frames[name] = job()
        df.to_csv(OUTPUT / f"{name}.csv", index=False)
        print(f"{name}: {df.shape[0]} rows x {df.shape[1]} columns -> output/{name}.csv")

    clean = clean_laptops(frames["laptops_keyed"])
    clean.to_csv(OUTPUT / "laptops_clean.csv", index=False)
    clean.to_excel(OUTPUT / "laptops_clean.xlsx", index=False, sheet_name="Laptops")
    print(f"laptops_clean: {clean.shape[0]} rows -> output/laptops_clean.csv and .xlsx")
    print(f"cheapest laptop: {clean.loc[clean['Price'].idxmin(), 'Model']} at ${clean['Price'].min():,.2f}")


if __name__ == "__main__":
    main()
