# How to crawl a website

Code for the DataFlirt article [How to Crawl a Website](https://dataflirt.com/blog/how-to-crawl-a-website/).

`crawl.py` crawls one website, or one section of it, and keeps every page it fetches. It is a teaching example: one file, one process, one request at a time.

## What it does

1. Reads `robots.txt` once and obeys it. If the file answers with a server error, the crawl stops before it starts.
2. Seeds the queue from the sitemaps that `robots.txt` names, plus the start URL.
3. Follows links breadth-first and stays under the start URL's path.
4. Normalises every URL (fragment, tracking parameters, parameter order, `index.html`, host case) so one page is queued once.
5. Waits between requests: the `Crawl-delay` from `robots.txt` if there is one, otherwise 1 second.
6. Waits and retries on HTTP 429 and 503, using `Retry-After` when the server sends it.
7. Saves the raw HTML of each page, plus its `ETag` and `Last-Modified`. The next run sends them back, so an unchanged page answers `304 Not Modified`.
8. Prints a short report: requests made, pages unchanged, URLs still waiting, sitemap URLs not fetched yet.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python crawl.py https://docs.python.org/3/ --max-pages 25
```

Run the same command a second time to see the `304` responses.

Before you run it, open `crawl.py` and put your own contact address in `USER_AGENT`.

## Output

Everything lands in `crawl-output/`:

- `pages/`: the raw HTML of each page, one file per URL
- `crawl.jsonl`: one line per request (URL, status, depth, time, new links found)
- `state.json`: the validators and content hash of every page, used by the next run

## Settings worth changing

| Setting | Default | What it controls |
|---|---|---|
| `DEFAULT_DELAY` | 1.0 | Seconds between requests when `robots.txt` sets no delay |
| `MAX_DEPTH` | 6 | How many clicks from the start URL the crawl goes |
| `MAX_URL_LENGTH` | 200 | Longer URLs are skipped |
| `KEEP_PARAMS` | `page` | Query parameters kept in a URL; every other one is dropped |
| `SKIP_EXTENSIONS` | files, images, feeds | URL endings that are never fetched |

## Limits

- The queue lives in memory. A stopped run starts again from the start URL; the saved validators make the repeat cheap.
- It reads links from the HTML the server sends. Links that appear only after JavaScript runs are not found.
- One request at a time, one host per run.
- It does not extract fields. It collects pages; parsing them is a separate step.

Tested with Python 3.13 on the Python documentation website.

## Use responsibly

Keep the delay, keep the page cap low while you test, and crawl only pages a website lets crawlers fetch.
