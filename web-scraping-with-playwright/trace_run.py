"""Record a trace of a short scrape, for the trace viewer.

Open the result with:  playwright show-trace trace.zip
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/app/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context()
    context.tracing.start(screenshots=True, snapshots=True)
    page = context.new_page()
    page.goto(URL)
    page.locator("#app-grid article.product-card").first.wait_for()
    page.get_by_role("button", name="Next").click()
    page.locator("#app-status", has_text="13 to 24").wait_for()
    print(page.locator("#app-status").inner_text())
    context.tracing.stop(path="trace.zip")
    browser.close()

print("trace.zip:", Path("trace.zip").stat().st_size // 1024, "KB")
