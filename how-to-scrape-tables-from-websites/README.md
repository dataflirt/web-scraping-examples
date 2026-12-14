# How to scrape tables from websites

Code for the DataFlirt article [How to Scrape Tables from Websites](https://dataflirt.com/blog/how-to-scrape-tables-from-websites/).

`scrape_tables.py` reads five kinds of table from [Brambleport](https://scraping-demo.netlify.app/), a fictional store that DataFlirt hosts for scraping practice. Each table form has its own function, and each function returns a pandas DataFrame.

## What it does

| Function | Table form | Practice page | Method |
|---|---|---|---|
| `plain_table()` | `<table>` with one header row | `/compare/laptops/` | `pandas.read_html()` |
| `plain_table_keyed()` | the same table, with each row's SKU and link | `/compare/laptops/` | BeautifulSoup |
| `merged_table()` | `rowspan`, `colspan`, two header rows, a footer row | `/compare/monitors/` | `read_html()`, then flatten headers and drop the footer |
| `spec_table()`, `spec_tables()` | two columns, no header row | product pages | `read_html()`, then one record per page |
| `div_grid()` | rows of `<div>` elements, no `<table>` | `/compare/keyboards/` | BeautifulSoup with CSS selectors |
| `js_table()` | drawn by JavaScript from a JSON file | `/compare/mice/` | request the JSON file |
| `js_table_rendered()` | the same table, read from a browser | `/compare/mice/` | Playwright, then `read_html()` |

`clean_laptops()` turns text cells (`$1,219.00`, `1.85 kg`) into numbers. `main()` writes every table to `output/` as CSV, plus one Excel file.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scrape_tables.py
```

To also read the JavaScript table through a real browser (needs Google Chrome installed):

```bash
python scrape_tables.py --browser
```

## Output

Checked against the live store on 14 December 2026 with Python 3.13:

```text
laptops: 40 rows x 11 columns -> output/laptops.csv
laptops_keyed: 40 rows x 13 columns -> output/laptops_keyed.csv
monitors: 16 rows x 8 columns -> output/monitors.csv
specs: 3 rows x 22 columns -> output/specs.csv
keyboards: 16 rows x 8 columns -> output/keyboards.csv
mice: 16 rows x 10 columns -> output/mice.csv
mice_rendered: 16 rows x 8 columns -> output/mice_rendered.csv
laptops_clean: 40 rows -> output/laptops_clean.csv and .xlsx
cheapest laptop: Kestrow Go 15.6 at $458.99
```

## Notes

- The script waits one second between requests (`DELAY`) and names itself in the `User-Agent` header. Put your own project name and contact page in `HEADERS` before you point it at another website.
- `pandas.read_html()` needs the HTML wrapped in `StringIO`. Current pandas reads a bare string as a file path.
- The selectors and table ids belong to Brambleport. Another website needs its own.
- Brambleport's products, prices and specs are made up.
