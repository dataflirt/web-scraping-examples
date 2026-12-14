"""The waiting mistake from the article: a ready flag that is already set when the next page starts loading."""
from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/app/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL)
    page.wait_for_selector('#app[data-loaded="true"]')      # correct for the first page
    page.locator("button.app-pager__next").click()
    page.wait_for_selector('#app[data-loaded="true"]')      # returns at once: the flag never went away
    print("after click, waiting on data-loaded only -> product cards:",
          page.locator("article.product-card").count(),
          "| skeletons:", page.locator(".skeleton-card").count())
    browser.close()
