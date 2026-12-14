# Web scraping with Puppeteer

Code for the DataFlirt article [Web Scraping with Puppeteer](https://dataflirt.com/blog/web-scraping-with-puppeteer/).

Seven short scripts. Each one scrapes a JavaScript-driven page of the practice store at https://scraping-demo.netlify.app/ (a fictional shop built for these examples) and prints what it found.

| Script | What it shows | Page |
|---|---|---|
| `01-listing.js` | Wait for the page's "ready" signal, then read the product cards | `/app/` |
| `02-read-json.js` | Read the JSON the page fetches, page after page | `/app/` |
| `03-load-more.js` | Click "Load more" until the button is gone | `/new-arrivals/` |
| `04-infinite-scroll.js` | Scroll until the page marks the end | `/bestsellers/` |
| `05-table.js` | Turn a JavaScript-drawn table into objects | `/compare/mice/` |
| `06-block-resources.js` | Skip images, fonts and media; compare with a normal load | `/bestsellers/` |
| `07-many-pages.js` | Scrape 12 product pages, one at a time and three at a time | `/app/product/?sku=...` |

`lib.js` holds the shared parts: the store's address, a launch helper that always closes the browser, and the function that reads a product card.

## Run it

Needs Node.js 22.12 or newer.

```bash
npm install
node 01-listing.js
```

`npm install` also downloads the Chrome build that Puppeteer drives. To use a Chrome that is already on your machine, skip the download and point Puppeteer at it:

```bash
PUPPETEER_SKIP_DOWNLOAD=1 npm install
PUPPETEER_EXECUTABLE_PATH="/path/to/chrome" node 01-listing.js
```

## Expected output

```text
$ node 01-listing.js
cards right after goto: 0
cards after waiting: 12
{ sku: 'BP-LAP-001', name: 'Orvane Go 14', price: 628 }

$ node 02-read-json.js
10 responses, 120 rows, 120 unique, feed says 120

$ node 03-load-more.js
3 clicks, 48 rows, page says 48

$ node 04-infinite-scroll.js
4 scrolls, 60 rows
page says: You have reached the end: 60 products.

$ node 05-table.js
16 rows, 8 columns
```

The store's data never changes, so those numbers stay the same. The timings printed by `06-block-resources.js` and `07-many-pages.js` depend on your connection.

## Notes

- Tested with Puppeteer 26.1.0 on Node.js 25.8.
- No script waits a fixed number of seconds. Each one waits for a selector, a response or a condition.
- Keep the page limit in `07-many-pages.js` low when you point this code at another website.
