# How to scrape a website

Code for the DataFlirt article [How to Scrape a Website](https://dataflirt.com/blog/how-to-scrape-a-website/).

Both scripts run against [Brambleport](https://scraping-demo.netlify.app/), a fictional practice store built for these examples. Its 120 products never change, so your output should match the article's line for line.

## What is here

- `scrape.py`: collects every product of the store into `products.csv`.
- `check_dynamic.py`: shows why a JavaScript-drawn page looks empty to a plain request, and where its data comes from.
- `requirements.txt`: pinned versions of Requests and Beautiful Soup.

## What `scrape.py` does

1. Opens the catalog and follows the "Next" link until the last page (10 pages, 12 products each).
2. Reads each product card: SKU, name, brand, category, price, rating, review count, stock flag, link.
3. Opens each product page for the fields the card does not carry: stock quantity, colour, listing date.
4. Waits 1 second after every request. Waits longer and retries on HTTP 429 and 503.
5. Stops with an error when a selector that must match finds nothing.
6. Compares the row count with the total the store prints. It writes the CSV only when they match.

That is 130 requests and about 3 minutes.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scrape.py
python check_dynamic.py
```

Before you point it at another website, put your own contact address in `USER_AGENT`.

## Output

`products.csv`, one row per product:

```
sku,name,brand,category,price,currency,rating,review_count,in_stock,stock_qty,colour,listed_on,url
BP-LAP-001,Orvane Go 14,Orvane,laptops,628.0,USD,4.2,5,False,0,Silver,2026-09-29,https://scraping-demo.netlify.app/product/orvane-go-14/
```

## Limits

- One process, one request at a time. It suits a few hundred pages.
- Nothing is saved until the whole run passes its count check. A long run on a real website should save as it goes.
- It reads server-rendered HTML only. `check_dynamic.py` shows the JSON route for pages drawn by JavaScript.
- The selectors belong to Brambleport. Another website needs its own.
