"""Baseline: the same 16 pages, but every job launches and closes its own browser."""
import asyncio
import time

from playwright.async_api import async_playwright

BASE = "https://scraping-demo.netlify.app"
SKUS = [f"BP-LAP-{n:03d}" for n in range(1, 17)]
SLOTS = 4


async def render(p, sku):
    browser = await p.chromium.launch()  # a new browser process per job
    try:
        page = await browser.new_page()
        await page.goto(f"{BASE}/app/product/?sku={sku}")
        await page.wait_for_selector("article.product .price")
        return await page.get_attribute(".product__price .price", "data-price")
    finally:
        await browser.close()


async def main():
    slots = asyncio.Semaphore(SLOTS)

    async def job(p, sku):
        async with slots:
            return await render(p, sku)

    start = time.perf_counter()
    async with async_playwright() as p:
        prices = await asyncio.gather(*(job(p, sku) for sku in SKUS))
    seconds = time.perf_counter() - start
    print(f"browser per job, {SLOTS} at a time: {len(prices)}/{len(SKUS)} pages in {seconds:.1f} s")


if __name__ == "__main__":
    asyncio.run(main())
