"""6. Messy HTML: the /deals/ page has generated class names, extra wrappers and a price split across tags."""
import csv
import re

from bs4 import BeautifulSoup

from common import fetch

soup = BeautifulSoup(fetch("/deals/"), "lxml")

first_link = soup.select_one('main a[href^="/product/"]')
print("classes near the first card:", first_link.parent["class"], first_link.parent.parent.parent["class"],
      first_link.find("div")["class"])


def labelled(card, label):
    """Value that follows a <b>label</b>: <b>SKU</b><i>BP-LAP-004</i>."""
    return card.find("b", string=label).find_next_sibling("i").get_text(strip=True)


def money(text):
    return float(text.replace("$", "").replace(",", ""))


deals = []
for link in soup.select('main a[href^="/product/"]'):       # anchor 1: the link address
    card = link.parent                                      # the card is the link's parent
    price_block = link.find_next_sibling("div")             # anchor 2: position, the block after the link
    now, was = price_block.find_all("div", recursive=False)
    saving = card.find("span", string=re.compile(r"^Save \d+%"))   # anchor 3: the visible words
    deals.append({
        "sku": labelled(card, "SKU"),
        "name": link.get_text(strip=True),
        "brand": saving.find_next_siblings("span")[-1].get_text(strip=True),
        "price": money(now.get_text(strip=True)),
        "was": money(was.get_text(strip=True)),
        "saving_percent": int(re.search(r"\d+", saving.get_text()).group()),
        "stock": labelled(card, "Stock"),
        "url": link["href"],
    })

price_div = soup.select_one('main a[href^="/product/"]').find_next_sibling("div").find("div")
print("split price .string:", price_div.string, "| strings:", list(price_div.strings), "| get_text():", price_div.get_text())

with open("deals.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(deals[0]))
    writer.writeheader()
    writer.writerows(deals)

print(len(deals), "deals -> deals.csv")
for deal in deals[:3]:
    print(deal)
wrong = [d["sku"] for d in deals if round((1 - d["price"] / d["was"]) * 100) != d["saving_percent"]]
print("rows where price, old price and saving disagree:", len(wrong))
