# XPath and CSS selectors for web scraping

Code for the DataFlirt article [XPath & CSS Selectors for Web Scraping](https://dataflirt.com/blog/xpath-and-css-selectors-for-web-scraping/).

`selector_tasks.py` runs the same selector tasks in CSS and in XPath against [Brambleport](https://scraping-demo.netlify.app/), a fictional store that DataFlirt hosts for scraping practice. It prints what each selector returns, so you can compare the two languages line by line.

## What it does

1. **Six tasks, both ways** (`TASKS`): select by tag and class, by attribute, by position, by text or number, from a label to its value, and up to a parent. Where CSS has no equivalent, the script says so.
2. **The class trap** (`class_matching()`): `@class="..."` compares the whole attribute, so it misses elements with several classes. The script also prints the XPath that `cssselect` builds from a CSS class selector.
3. **Messy markup** (`deals()`): the `/deals/` page has generated class names, extra wrappers and a price split across four tags. The function reads all 26 deals without using a class name, and saves them to `output/deals.json`.
4. **In a browser** (`browser_check()`, optional): the same two languages as Playwright locators.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python selector_tasks.py
```

To also run the Playwright locators (needs Google Chrome installed):

```bash
python selector_tasks.py --browser
```

## Output

Checked against the live store on 14 December 2026 with Python 3.13. The end of the run:

```text
Matching one class out of several  (/catalog/)
  CSS    p.stock--in: 9 found
  XPath  //p[@class="stock--in"]: 0 found
  XPath  //p[contains(@class, "stock--in")]: 9 found

Deals page  (/deals/): 26 records, 26 complete
  {"sku": "BP-LAP-004", "name": "Orvane Studio 16", "url": "/product/orvane-studio-16/", "price": "$2,368.00", "was": "$2,849.00", "saving": "Save 17%", "stock": "In stock"}
  saved to output/deals.json

Playwright locators  (/catalog/)
  CSS: 11 found
  XPath: 11 found
```

## Notes

- `::text` and `::attr()` are Parsel and Scrapy additions. A browser's `querySelectorAll` rejects them.
- lxml implements XPath 1.0. Functions from later versions, `ends-with()` among them, raise an error.
- The script waits one second between requests and names itself in the `User-Agent` header. Put your own project name and contact page in `HEADERS` before you point it at another website.
- The selectors belong to Brambleport's markup. Its products and prices are made up.
