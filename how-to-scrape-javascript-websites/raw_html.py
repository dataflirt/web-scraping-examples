"""Step 1. Fetch the page the way a plain scraper does, and count what came back."""
import requests
from bs4 import BeautifulSoup

URL = "https://scraping-demo.netlify.app/app/"
USER_AGENT = "js-scraping-example/1.0 (you@example.com)"  # put your own contact address here

response = requests.get(URL, headers={"User-Agent": USER_AGENT}, timeout=30)
soup = BeautifulSoup(response.text, "html.parser")

print("status:", response.status_code)
print("bytes of HTML:", len(response.content))
print("product cards:", len(soup.select("article.product-card")))
print("container:", soup.select_one("#app"))
print("scripts:", [tag["src"] for tag in soup.select("script[src]") if tag["src"].startswith("/assets/")])
