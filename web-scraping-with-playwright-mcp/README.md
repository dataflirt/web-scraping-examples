# Web scraping with Playwright MCP

Code for the DataFlirt article [Web Scraping with Playwright MCP: Cut Tokens & Get the Data](https://dataflirt.com/blog/web-scraping-with-playwright-mcp/).

`drive_store.py` is a small MCP client in Python. It starts the Playwright MCP server (`@playwright/mcp` 0.0.87) over stdio and calls its tools one by one, the way an AI client does. The calls are fixed in the script, so every run makes the same moves. In an AI client, the model picks the calls.

It runs on [Brambleport](https://scraping-demo.netlify.app/), a fictional store that DataFlirt hosts for scraping practice. Its `/app/` pages and its mouse comparison table are drawn by JavaScript.

## What the script does

| Step | Tools called | What it shows |
|---|---|---|
| 1 | `tools/list` | the 25 tools the server offers, and the size of their descriptions |
| 2 | `browser_navigate`, `browser_snapshot`, `browser_wait_for`, `browser_find` | a snapshot taken too early shows "Loading products"; after a wait it shows 12 cards |
| 3 | `browser_click`, `browser_wait_for`, `browser_snapshot`, `browser_evaluate` | all 10 listing pages read from snapshots, then one page read as JSON; a click with an old ref fails |
| 4 | `browser_network_requests`, `browser_network_request` | the `/api/products` call behind the page, and its JSON body |
| 5 | `browser_navigate`, `browser_wait_for`, `browser_evaluate` | the 16 rows of a table drawn by JavaScript |

It prints how many characters each step returned. Every character a tool returns goes into the model's context in an AI client.

## Run it

You need Python 3.10 or newer, Node.js 20 or newer (for `npx`) and Google Chrome, which the server uses by default.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python drive_store.py
```

Arguments after the script name are passed to the server, for example `python drive_store.py --viewport-size 1280x720`.

The server writes snapshot files into a temporary folder, which the script removes when it ends.

## Output of one run

```
== 1. What the server offers
  25 tools, tool list is 25,838 characters

== 2. Open the JavaScript listing
  browser_navigate: 1.56 s, 272 characters back
  snapshot at once: 0 cards, 'Loading products' shown: True
  after browser_wait_for (1.33 s): 12 cards, 9,594 characters
  browser_find 'Studio': Found 4 matches for "Studio":, 963 characters

== 3. Read all 10 pages from snapshots
  10 pages, 120 product cards, 97,152 characters of snapshots, 12.4 s
  browser_evaluate on the last page: 12 rows in 1,501 characters
  first row: {'sku': 'BP-CHG-005', 'name': 'Kestrow 65W USB-C Charger', 'price': '$48.99'}
  browser_click: ERROR Error: Ref e248 not found in the current page snapshot. Try capturing new snapshot.
  click with a ref from page 1: error=True

== 4. Find the JSON behind the page
  browser_network_requests: 148. [GET] https://scraping-demo.netlify.app/api/products => [200]
  response body: 5,846 characters, keys ['items', 'count', 'total', 'next_cursor', 'has_more'], 12 products

== 5. A table drawn by JavaScript
  16 rows, first: ['Vantelo Glide', 'Vantelo', '4,000 DPI optical', '3', '2.4 GHz wireless', '85 g', '$38.99', '4']

== Session totals
  42 tool calls, 119,221 characters returned, 20.8 s
```

Times change from run to run. The character counts stay the same while the store's pages stay the same.

## Notes

- The server is started with `--headless --isolated --codegen python`. `--isolated` keeps the browser profile in memory, so nothing is saved between runs.
- With `--codegen python`, each tool result carries a "Ran Playwright code" block. Some blocks still come out in JavaScript (the waits and `evaluate` calls), so check them before you paste them into a script.
- `browser_run_code_unsafe` runs any JavaScript inside the server process. The script never calls it.
