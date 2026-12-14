"""Time a browser launch against creating a browser context."""
import time

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    started = time.perf_counter()
    browser = p.chromium.launch()
    first_launch = (time.perf_counter() - started) * 1000
    contexts = []
    for _ in range(5):
        started = time.perf_counter()
        context = browser.new_context()
        contexts.append(round((time.perf_counter() - started) * 1000))
        context.close()
    started = time.perf_counter()
    second = p.chromium.launch()
    second_launch = (time.perf_counter() - started) * 1000
    print(f"launch {first_launch:.0f} ms, second launch {second_launch:.0f} ms, contexts {contexts} ms")
    browser.close()
    second.close()
