"""One shared browser, a bounded pool of contexts, jobs pulled from a queue.

Renders 16 JavaScript-only product pages of the Brambleport practice store.
Each job gets a fresh browser context: isolated cookies and storage, no new browser process.
"""
import asyncio
import time

from playwright.async_api import async_playwright

BASE = "https://scraping-demo.netlify.app"
SKUS = [f"BP-LAP-{n:03d}" for n in range(1, 17)]
SLOTS = 4  # pages rendered at the same time by one browser


async def render(browser, sku):
    context = await browser.new_context()  # cheap and isolated
    try:
        page = await context.new_page()
        await page.goto(f"{BASE}/app/product/?sku={sku}")
        await page.wait_for_selector("article.product .price")
        title = await page.inner_text(".product__title")
        price = await page.get_attribute(".product__price .price", "data-price")
        return {"sku": sku, "title": title, "price": price}
    finally:
        await context.close()  # frees the slot's memory


async def worker(browser, jobs, results):
    while True:
        sku = await jobs.get()
        try:
            results.append(await render(browser, sku))
        except Exception as exc:  # a failed job is recorded, the worker keeps going
            results.append({"sku": sku, "error": type(exc).__name__})
        finally:
            jobs.task_done()


async def main():
    jobs = asyncio.Queue()
    for sku in SKUS:
        jobs.put_nowait(sku)
    results = []
    start = time.perf_counter()
    async with async_playwright() as p:
        browser = await p.chromium.launch()  # launched once for all jobs
        workers = [asyncio.create_task(worker(browser, jobs, results)) for _ in range(SLOTS)]
        await jobs.join()
        for w in workers:
            w.cancel()
        await browser.close()
    seconds = time.perf_counter() - start
    for row in sorted(results, key=lambda r: r["sku"]):
        print(row)
    ok = sum(1 for r in results if "error" not in r)
    print(f"shared browser, {SLOTS} contexts: {ok}/{len(SKUS)} pages in {seconds:.1f} s")


if __name__ == "__main__":
    asyncio.run(main())
