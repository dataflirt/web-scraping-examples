"""5. Moving around the tree: children, parents and siblings."""
from bs4 import BeautifulSoup

from common import fetch

soup = BeautifulSoup(fetch("/product/orvane-go-14/"), "lxml")

# Down: the features list.
features = soup.select_one("ul.product__features")
print("features:", [li.get_text() for li in features.find_all("li")][:2], "...")

# Sideways: a <dl> holds label and value as neighbours, <dt> then <dd>.
meta = {dt.get_text(): dt.find_next_sibling("dd").get_text() for dt in soup.select("dl.product__meta dt")}
print("meta:", meta)

# One value by its label.
label = soup.find("dt", string="Colour")
print("colour:", label.find_next_sibling("dd").get_text())

# A table with no header row: two cells per row, name then value.
specs = {}
for row in soup.select("table#specs tr"):
    name, value = row.find_all("td")
    specs[name.get_text()] = value.get_text()
print("specs:", len(specs), "rows | Memory:", specs["Memory"], "| Weight:", specs["Weight"])

# Up: from a small tag to the block that holds it.
review_title = soup.find("h3", string="Happy with it")
review = review_title.find_parent("article")
print("review:", review["data-review-id"], "| rating:", review["data-rating"],
      "| author:", review.select_one(".review__author").get_text())

# Every link on the page, with relative addresses made absolute.
from urllib.parse import urljoin
links = [urljoin("https://scraping-demo.netlify.app/product/orvane-go-14/", a["href"]) for a in soup.find_all("a", href=True)]
print("links:", len(links), "| unique:", len(set(links)), "| breadcrumb:", [a.get_text() for a in soup.select("nav.breadcrumb a")])

# The whitespace trap: with html.parser or lxml, the gaps between tags are strings too.
dl = soup.select_one("dl.product__meta")
print("dl .contents:", len(dl.contents), "items | tags only:", len(dl.find_all(True, recursive=False)))
print("first .next_sibling of a dt-dd pair:", repr(dl.find("dd").next_sibling), "| find_next_sibling:", dl.find("dd").find_next_sibling().name)
