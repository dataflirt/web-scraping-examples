"""4. Getting values out of a tag: text, strings and attributes. And the None error."""
from bs4 import BeautifulSoup

from common import fetch

soup = BeautifulSoup(fetch("/product/orvane-go-14/"), "lxml")

title = soup.select_one("h1.product__title")
print(".string:", repr(title.string), "| its type:", type(title.string).__name__)

# A tag with several children has no single string.
rating = soup.select_one(".product__rating")
print("rating .string:", rating.string)
print("rating get_text():", repr(rating.get_text()))
print("rating get_text(' ', strip=True):", repr(rating.get_text(" ", strip=True)))
print("rating stripped_strings:", list(rating.stripped_strings))

# Attributes: a tag behaves like a dictionary.
price = soup.select_one(".product__price .price")
print("price text:", price.get_text(), "| data-price:", price["data-price"], "| as number:", float(price["data-price"]))
print("all attributes:", price.attrs)
print("class is a list:", soup.select_one(".product__stock")["class"])
print("missing attribute with .get():", price.get("data-sale"))

image = soup.select_one("img.product__image")
print("image src:", image["src"])

# The most common error in a first scraper.
# Searching the whole page finds an old price, but it belongs to a related product further down.
print("old price, whole page:", soup.select_one(".price--was"))
product = soup.select_one("article.product")   # search inside the product block only
was = product.select_one(".price--was")        # this product has no old price
print("old price, inside the product:", was)
try:
    print(was.get_text())
except AttributeError as error:
    print("AttributeError:", error)
print("guarded:", was.get_text() if was else None)
