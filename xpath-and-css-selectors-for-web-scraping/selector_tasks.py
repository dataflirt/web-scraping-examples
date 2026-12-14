"""XPath and CSS selectors, side by side, on the Brambleport practice store.

Brambleport (https://scraping-demo.netlify.app/) is a fictional store that
DataFlirt hosts for scraping practice. This script runs each selector task
twice, once in CSS and once in XPath, and prints what each one returns.

    python selector_tasks.py            the tasks, then the deals page
    python selector_tasks.py --browser  also run two locators in Chrome
"""

import argparse
import json
import os
import time

import requests
from cssselect import GenericTranslator
from parsel import Selector

BASE = "https://scraping-demo.netlify.app"
# Put your own project name and contact page here.
HEADERS = {"User-Agent": "selector-tutorial/1.0 (+https://dataflirt.com/blog/xpath-and-css-selectors-for-web-scraping/)"}
DELAY = 1.0  # seconds between requests

_pages = {}


def page(path):
    """Fetch one page of the store once, and parse it."""
    if path not in _pages:
        if _pages:
            time.sleep(DELAY)
        response = requests.get(BASE + path, headers=HEADERS, timeout=30)
        response.raise_for_status()
        _pages[path] = Selector(text=response.text)
    return _pages[path]


# (label, page, CSS selector or None, XPath expression)
TASKS = [
    ("1. By tag and class", "/catalog/",
     "h2.product-card__title::text",
     '//h2[@class="product-card__title"]/text()'),
    ("2. By attribute value", "/catalog/",
     'article[data-in-stock="true"]::attr(data-sku)',
     '//article[@data-in-stock="true"]/@data-sku'),
    ("2. By the start of an attribute", "/catalog/",
     'a[href^="/product/"]::attr(href)',
     '//a[starts-with(@href, "/product/")]/@href'),
    ("3. By position", "/catalog/",
     "article.product-card:nth-child(3) h2::text",
     "(//article)[3]//h2/text()"),
    ("3. The last item", "/catalog/",
     ".pagination__item:last-child a::text",
     '//li[@class="pagination__item"][last()]/a/text()'),
    ("4. By the text it holds", "/catalog/",
     None,
     '//h2[contains(text(), "Studio")]/text()'),
    ("4. By a number in an attribute", "/catalog/",
     None,
     "//article[@data-price > 2000]//h2/text()"),
    ("5. The value beside a label", "/product/orvane-go-14/",
     None,
     '//dt[text()="Colour"]/following-sibling::dd[1]/text()'),
    ("5. A table cell beside a label", "/product/orvane-go-14/",
     None,
     '//table[@id="specs"]//td[text()="Weight"]/following-sibling::td/text()'),
    ("6. Up to the parent card", "/catalog/",
     "article:has(.stock--out) h2::text",
     '//p[text()="Out of stock"]/ancestor::article//h2/text()'),
]


def run_tasks():
    for label, path, css, xpath in TASKS:
        doc = page(path)
        by_xpath = doc.xpath(xpath).getall()
        print(f"\n{label}  ({path})")
        if css:
            by_css = doc.css(css).getall()
            print(f"  CSS    {css}")
            print(f"         {len(by_css)} found: {by_css[:3]}")
        else:
            print("  CSS    no equivalent")
        print(f"  XPath  {xpath}")
        print(f"         {len(by_xpath)} found: {by_xpath[:3]}")
        if css and by_css != by_xpath:
            print("  NOTE   the two results differ")


def class_matching():
    """Why @class="..." fails on elements with several classes."""
    doc = page("/catalog/")
    print("\nMatching one class out of several  (/catalog/)")
    for label, result in [
        ('CSS    p.stock--in', doc.css("p.stock--in")),
        ('XPath  //p[@class="stock--in"]', doc.xpath('//p[@class="stock--in"]')),
        ('XPath  //p[contains(@class, "stock--in")]', doc.xpath('//p[contains(@class, "stock--in")]')),
    ]:
        print(f"  {label}: {len(result)} found")
    print("  cssselect turns p.stock--in into:")
    print("  " + GenericTranslator().css_to_xpath("p.stock--in"))


def deals():
    """The deals page: generated class names, extra wrappers, a split price.

    No class name is used. Each card is found from its "SKU" label, and each
    field from text or structure inside that card.
    """
    doc = page("/deals/")
    records = []
    for card in doc.xpath('//b[text()="SKU"]/../..'):
        records.append({
            "sku": card.xpath('.//b[text()="SKU"]/following-sibling::i[1]/text()').get(),
            "name": card.xpath('.//a[starts-with(@href, "/product/")]//span/text()').get(),
            "url": card.xpath('.//a[starts-with(@href, "/product/")]/@href').get(),
            "price": card.xpath('string(.//span[text()="$"]/..)').get(),
            "was": card.xpath('.//span[starts-with(text(), "$") and string-length(text()) > 1]/text()').get(),
            "saving": card.xpath('.//span[starts-with(text(), "Save")]/text()').get(),
            "stock": card.xpath('.//b[text()="Stock"]/following-sibling::i[1]/text()').get(),
        })
    return records


def browser_check():
    """The same two selector languages as Playwright locators (needs Chrome)."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        tab = browser.new_page(user_agent=HEADERS["User-Agent"])
        tab.goto(BASE + "/catalog/")
        by_css = tab.locator('article[data-in-stock="true"]').count()
        by_xpath = tab.locator('xpath=//article[@data-in-stock="true"]').count()
        browser.close()
    print(f"\nPlaywright locators  (/catalog/)\n  CSS: {by_css} found\n  XPath: {by_xpath} found")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--browser", action="store_true", help="also run two locators in Chrome")
    args = parser.parse_args()

    run_tasks()
    class_matching()

    records = deals()
    print(f"\nDeals page  (/deals/): {len(records)} records, {sum(1 for r in records if all(r.values()))} complete")
    for record in records[:2]:
        print("  " + json.dumps(record))
    os.makedirs("output", exist_ok=True)
    with open("output/deals.json", "w") as f:
        json.dump(records, f, indent=2)
    print("  saved to output/deals.json")

    if args.browser:
        browser_check()


if __name__ == "__main__":
    main()
