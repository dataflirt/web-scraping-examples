"""Show why a JavaScript-drawn page looks empty to a plain request,
and where its data really comes from."""
import requests
from bs4 import BeautifulSoup

BASE = "https://scraping-demo.netlify.app"
HEADERS = {"User-Agent": "first-scraper/1.0 (contact: you@example.com)"}

page = requests.get(f"{BASE}/app/", headers=HEADERS, timeout=20)
soup = BeautifulSoup(page.text, "html.parser")
print("product cards in the raw HTML:", len(soup.select("article.product-card")))

data = requests.get(f"{BASE}/api/products", headers=HEADERS, timeout=20).json()
print("products in the JSON response:", len(data["items"]), "of", data["total"])
print("first product:", data["items"][0]["sku"], data["items"][0]["name"], data["items"][0]["price"])
print("next cursor:", data["next_cursor"])
