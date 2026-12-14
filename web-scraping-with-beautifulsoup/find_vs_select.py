"""3. The same questions asked twice: with find / find_all, and with select / select_one."""
import re

from bs4 import BeautifulSoup

from common import fetch

soup = BeautifulSoup(fetch("/catalog/"), "lxml")

# Every product card on the page.
a = soup.find_all("article", class_="product-card")
b = soup.select("article.product-card")
print("cards:", len(a), len(b), "| same tags:", a == b)

# The first product name.
print("first name:", soup.find("h2", class_="product-card__title").get_text(),
      "|", soup.select_one("h2.product-card__title").get_text())

# Cards with an attribute value: products that are out of stock.
a = soup.find_all("article", attrs={"data-in-stock": "false"})
b = soup.select('article[data-in-stock="false"]')
print("out of stock:", len(a), len(b))

# A tag inside a tag inside a tag: select reads like the page's CSS.
a = [card.find("p", class_="product-card__price").find("span", class_="price").get_text()
     for card in soup.find_all("article", class_="product-card")]
b = [tag.get_text() for tag in soup.select("article.product-card .product-card__price .price")]
print("prices with find:", len(a), a[:3])
print("prices with select:", len(b), "<- more than 12: discounted cards hold an old price with the class 'price' too")
b = [card.select_one(".product-card__price .price").get_text() for card in soup.select("article.product-card")]
print("prices with select_one per card:", len(b), "| same:", a == b)

# Things CSS cannot say: match on the text, or on your own function.
print("stock lines that start with 'Only':",
      [tag.get_text() for tag in soup.find_all("p", string=re.compile(r"^Only \d+ left"))])
cheap = soup.find_all(lambda tag: tag.name == "article" and float(tag.get("data-price", 0)) < 500)
print("cards under $500:", [card["data-sku"] for card in cheap])

# limit and the one-result forms.
print("first two links:", [link["href"] for link in soup.find_all("a", class_="product-card__link", limit=2)])
print("no match -> find:", soup.find("article", class_="nope"), "| select_one:", soup.select_one("article.nope"),
      "| find_all:", soup.find_all("article", class_="nope"))
