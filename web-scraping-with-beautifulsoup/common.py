"""Shared by every script: one polite fetch function."""
import requests

BASE = "https://scraping-demo.netlify.app"
USER_AGENT = "beautifulsoup-example/1.0 (you@example.com)"  # put your own contact address here


def fetch(path):
    """Return the HTML of one page of the practice store as text."""
    response = requests.get(BASE + path, headers={"User-Agent": USER_AGENT}, timeout=30)
    response.raise_for_status()
    return response.text
