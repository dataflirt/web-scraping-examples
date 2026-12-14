"""Async Playwright: one browser, isolated contexts, several pages at once.

Reads 12 JavaScript-drawn product pages one at a time, then four at a time,
and prints how long each run took.
"""
import asyncio
import time

from playwright.async_api import async_playwright

BASE = "https://scraping-demo.netlify.app"
SKUS = [f"BP-LAP-{n:03d}" for n in range(1, 13)]
LIMIT = 4                                        # pages open at the same time


async def read_product(context, sku):
    page = await context.new_page()
    try:
        await page.goto(f"{BASE}/app/product/?sku={sku}")
        product = page.locator("#app[data-loaded='true'] article.product")
        return {
            "sku": await product.get_attribute("data-sku"),
            "name": await product.locator(".product__title").inner_text(),
            "price": await product.locator(".product__price .price").first.get_attribute("data-price"),
            "specs": await page.locator("table#specs tr").count(),
        }
    finally:
        await page.close()


async def run(context, limit):
    gate = asyncio.Semaphore(limit)

    async def guarded(sku):
        async with gate:
            return await read_product(context, sku)

    started = time.perf_counter()
    rows = await asyncio.gather(*(guarded(sku) for sku in SKUS))
    return rows, time.perf_counter() - started


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        one, one_seconds = await run(context, 1)
        await context.close()
        context = await browser.new_context()    # a fresh context, so the second run has no cache
        many, many_seconds = await run(context, LIMIT)
        print(f"1 at a time: {len(one)} pages in {one_seconds:.1f} s")
        print(f"{LIMIT} at a time: {len(many)} pages in {many_seconds:.1f} s | same rows: {one == many}")
        print(many[0])

        # Two contexts in one browser share nothing: storage set in one is absent in the other.
        other = await browser.new_context()
        page_a, page_b = await context.new_page(), await other.new_page()
        await page_a.goto(BASE + "/")
        await page_b.goto(BASE + "/")
        await page_a.evaluate("localStorage.setItem('seen', 'yes')")
        print("context A:", await page_a.evaluate("localStorage.getItem('seen')"),
              "| context B:", await page_b.evaluate("localStorage.getItem('seen')"))
        await browser.close()


asyncio.run(main())
