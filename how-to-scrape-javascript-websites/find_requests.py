"""Step 2. Open the page in a browser and list the data requests it makes in the background.

This is the Network tab of the developer tools, as a script.
"""
from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/app/"


def log_data_response(response):
    # "fetch" and "xhr" are the request types a page uses to load data after it opens.
    if response.request.resource_type in ("fetch", "xhr"):
        content_type = response.headers.get("content-type", "")
        print(response.status, response.request.method, response.url, "|", content_type)


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.on("response", log_data_response)   # register before goto, or early requests are missed
    page.goto(URL)
    page.wait_for_selector('#app[data-loaded="true"]')
    browser.close()
