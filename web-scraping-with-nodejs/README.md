# Web scraping with Node.js

Code for the DataFlirt article [Web Scraping with Node.js](https://dataflirt.com/blog/web-scraping-with-nodejs/).

Five scripts, one per step in the article. Each reads [Brambleport](https://scraping-demo.netlify.app/), DataFlirt's fictional practice store, and prints what it found. HTTP is Node's built-in `fetch`; HTML parsing is Cheerio.

## File tree

```
web-scraping-with-nodejs/
├── lib/http.js         fetchHtml(): contact address, timeout, status check, retries with backoff
├── fetch.js            what the built-in fetch returns, and what it does not do (no throw on 404, no timeout)
├── parse.js            Cheerio: load, select, map to objects, extract()
├── concurrency.js      10 pages one at a time, three at a time (p-limit) and all at once, timed
├── scrape.js           the whole job: 10 catalog pages -> 120 product pages -> products.jsonl + products.csv
├── limits.js           a JavaScript-drawn page: zero products for Cheerio
├── package.json        pinned dependencies
├── package-lock.json   the exact tree that was tested
└── README.md
```

## Run it

Needs Node.js 20.18.1 or newer.

```bash
npm ci
node fetch.js
node parse.js
node concurrency.js
node scrape.js
node limits.js
```

## What to look for

- `fetch.js`: `/catalog/?page=11` does not exist. `fetch` resolves with `status: 404`, `ok: false` and throws nothing. `fetchHtml()` in `lib/http.js` throws `HTTP 404 for ...` instead.
- `parse.js`: `.text()` on 12 matches joins all 12 names into one string. A missing attribute is `undefined` and a missing element is an empty string; neither throws.
- `concurrency.js`: the same 10 pages took about 890 ms one at a time, 460 ms three at a time and 100 ms all at once (median of five rounds; your numbers will differ). `Promise.all` loses every result when one page fails; `Promise.allSettled` keeps the other three.
- `scrape.js`: 129 requests, never more than four open at once. Writes `products.jsonl` (120 lines) and `products.csv` (120 rows and a header). Rows are written in the order pages finish, which is not the catalog order.
- `limits.js`: `/catalog/` holds 12 product cards, `/app/` holds 0.

## Limits

- The selectors are written for this practice store. Another website needs its own.
- No browser. For pages drawn by JavaScript, see the `how-to-scrape-javascript-websites` folder.
- Retries cover timeouts, network errors, 429 and 5xx responses. A 404 fails at once.

Tested with Node.js 25.8.2, cheerio 1.2.0, p-limit 7.3.3 and csv-stringify 6.9.0.

## Use responsibly

The practice store is made to be scraped. On any other website, keep the concurrency limit low and collect only pages the website lets automated clients fetch.
