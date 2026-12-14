"""Turn HTML into Product records. No network code lives here."""
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .models import Product


def catalog_links(html, page_url, parser="lxml"):
    """Return the product URLs on one catalog page, and the next page's URL or None."""
    soup = BeautifulSoup(html, parser)
    links = [urljoin(page_url, a["href"]) for a in soup.select("#product-list a.product-card__link")]
    if not links:
        raise ValueError(f"no product links on {page_url}")
    next_link = soup.select_one('a.pagination__next[rel="next"]')
    return links, urljoin(page_url, next_link["href"]) if next_link else None


def parse_product(html, url, parser="lxml"):
    """Read one product page. A missing node raises, so a layout change cannot pass quietly."""
    soup = BeautifulSoup(html, parser)
    root = soup.select_one("article.product")
    if root is None:
        raise ValueError(f"no product on {url}")
    meta = {dt.get_text(strip=True): dt.find_next_sibling("dd") for dt in root.select("dl.product__meta dt")}
    count_text = root.select_one(".rating__count").get_text()
    return Product(
        sku=root["data-sku"],
        name=root.select_one("h1.product__title").get_text(strip=True),
        brand=root["data-brand"],
        category=root["data-category"],
        price=float(root.select_one(".product__price .price")["data-price"]),
        rating=float(root.select_one(".product__rating")["data-rating"]),
        review_count=int(count_text.strip("()").split()[0]),
        stock_qty=int(root.select_one(".product__stock")["data-stock-qty"]),
        colour=meta["Colour"].get_text(strip=True),
        listed_on=meta["Listed on"].find("time")["datetime"],
        url=url,
    )
