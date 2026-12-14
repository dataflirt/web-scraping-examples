# How to scrape ecommerce data

Code for the DataFlirt article [How to Scrape Ecommerce Data](https://dataflirt.com/blog/how-to-scrape-ecommerce-data/).

The script runs against [Brambleport](https://scraping-demo.netlify.app/), a fictional practice store built for these examples. Its 120 products never change, so your output should match the article's.

## What is here

- `feed.py`: builds `products.jsonl`, one record per product.
- `requirements.txt`: pinned versions of Requests and Beautiful Soup.

## What `feed.py` does

1. Reads the product count the store prints on its catalog page (120).
2. Reads every product URL from `sitemap.xml`.
3. Opens each product page and reads its JSON-LD `Product` block: SKU, name, brand, category, price, currency, availability, rating, review count, images.
4. Reads the HTML for the fields the JSON-LD does not carry on this store: the crossed-out list price, the stock quantity and the specification table.
5. Compares the JSON-LD price with the price shown on the page. A mismatch stops the run.
6. Stops when a selector that must match finds nothing.
7. Compares three counts: the store's printed total, the sitemap's product URLs and the unique SKUs. It writes the feed only when all three agree.
8. Stamps every record with `scraped_at`, in UTC.

It waits 1 second after every request, and waits longer on HTTP 429 and 503. That is 122 requests and about 3 minutes.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python feed.py
```

Expected output:

```
store prints 120 products, sitemap lists 120, unique SKUs 120
wrote 120 records to products.jsonl
26 carry a list price above the selling price (HTML only)
7 are out of stock
```

Before you point it at another website, put your own contact address in `USER_AGENT`.

## Limits

The practice store has no product variants, no location-dependent prices and no bot protection. The article explains how those change a feed on real stores. This script does not handle them.

## Licence

MIT, copyright DataFlirt. See the repository's `LICENSE`.
