# Web scraping with AI: measuring and checking LLM extraction

Code for the DataFlirt article [Web Scraping with AI: What LLMs Do Well & Where They Break](https://dataflirt.com/blog/web-scraping-with-ai/).

`measure_extraction.py` runs against [Brambleport](https://scraping-demo.netlify.app/), a fictional store that DataFlirt hosts for scraping practice. It answers two questions before you add a language model to a scraper: how much text each page would send to the model, and how to check what comes back.

The script calls no model and needs no API key. Model costs it prints are estimates from the prices you pass in.

## What it does

1. **Selectors as the baseline** (`by_selectors()`): reads ten fields from each product page with CSS selectors and times the parse.
2. **A cross-check** (`by_json_ld()`): reads the same fields from the page's JSON-LD block and counts the pages where both agree.
3. **Model input size** (`model_inputs()`): measures three things you could send to a model (raw HTML, the `<main>` element, and the visible text of `<main>`) and estimates tokens at about 4 characters each.
4. **Cost per page** (`--price`): prices one extraction per page, plus about 50 output tokens for the JSON record, for any input and output prices you give.
5. **A record check** (`check_record()`): flags missing fields and any value that does not appear in the page's text or attributes. Run it on model output before you store a record.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python measure_extraction.py --pages 12 --price small=0.10,0.50 --price large=2,10
python measure_extraction.py --demo-check
```

`--price NAME=INPUT,OUTPUT` takes dollars per million tokens. Copy current prices from your provider's price list; they change.

## Output

Checked against the live store on 14 December 2026 with Python 3.13. Parse times vary from run to run.

```text
Pages measured: 12
Selector parse time per page: median 15.3 ms, max 61.7 ms
Selector record matches JSON-LD on 12 of 12 pages
Example record: {"sku": "BP-LAP-001", "name": "Orvane Go 14", "brand": "Orvane", "price": 628.0, "currency": "USD", "in_stock": false, "rating": 4.2, "review_count": 5, "colour": "Silver", "warranty": "3-year"}

Model input per page (median characters, estimated tokens at 4 characters each):
  raw HTML       16,600 characters  ~ 4,150 tokens
  <main> HTML     9,442 characters  ~ 2,360 tokens
  <main> text     1,643 characters  ~   411 tokens
  output JSON       200 characters  ~    50 tokens
```

`--demo-check` takes a correct record, changes three fields by hand, and runs `check_record()` on both:

```text
Selector record:    no problems
Hand-edited record: ['price: 599.0 is not on the page', "colour: 'Space Grey' is not on the page", "warranty: '5-year' is not on the page"]
```

## Notes

- The 4-characters-per-token rule is rough. Use your provider's token counter for exact figures.
- `check_record()` proves a value is on the page. It cannot tell when a real value sits in the wrong field, so compare a sample of records with their pages by hand.
- The script waits one second between requests and names itself in the `User-Agent` header. Put your own project name and contact page in `HEADERS` before you point it at another website.
- Brambleport's products and prices are made up.
