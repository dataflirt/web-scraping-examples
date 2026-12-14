# How to scrape Amazon product data

Code for the DataFlirt article [How to Scrape Amazon Product Data](https://dataflirt.com/blog/how-to-scrape-amazon-product-data/).

The script never requests Amazon. It runs against [Brambleport](https://scraping-demo.netlify.app/), a fictional practice store built for these examples. Its pages never change, so your output should match the article's. The article explains where each field sits on an Amazon product page. This code shows the parsing habits those fields need.

## What is here

- `fields.py`: reads 26 products and writes `records.jsonl`, one record per product.
- `requirements.txt`: pinned versions of Requests and Beautiful Soup.

## What `fields.py` does

1. Reads the 26 cards on `/deals/`. That page has no meaningful class names, and every price is split across four tags.
2. Joins each split price and keeps the crossed-out price in its own field. `money()` stops the run when a text holds two prices or none.
3. Reads the bestseller list: 12 ranks from the HTML and 48 from the JSON batches the page loads on scroll.
4. Opens each product page and reads every label and value by the label's text, never by row number.
5. Compares the price on the listing with the price on the product page. A mismatch stops the run.
6. Stops when the crossed-out price is not above the price, or when the SKU label is missing.
7. Stores each rank with the list it came from and the time it was read. A product with no rank gets `null`.

It waits 1 second after every request, and waits longer on HTTP 429 and 503. That is 32 requests and about 45 seconds.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python fields.py
```

Expected output:

```
26 deal cards, 60 bestseller ranks, 32 requests
wrote 26 records to records.jsonl
listing price matched the product page on 26 of 26
14 of them hold a bestseller rank, 12 hold none
34 different labels read by name
```

Before you point it at another website, put your own contact address in `USER_AGENT`.

## Limits

The practice store has one seller, no product variations, no delivery locations and no bot protection. The article explains how those change a row on Amazon. This script does not handle them.

## Licence

MIT, copyright DataFlirt. See the repository's `LICENSE`.
