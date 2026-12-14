"""1. Fetch one product page, turn it into a soup, read three fields."""
from bs4 import BeautifulSoup

from common import fetch

html = fetch("/product/orvane-go-14/")
soup = BeautifulSoup(html, "html.parser")

print("type of html:", type(html).__name__, "of", len(html), "characters")
print("type of soup:", type(soup).__name__)
print("page title:", soup.title.string)
print("name:", soup.find("h1").get_text())
print("price:", soup.select_one(".product__price .price").get_text())
print("tags in the tree:", len(soup.find_all(True)))
