# Web scraping with BeautifulSoup

Code for the DataFlirt article [Web Scraping with BeautifulSoup](https://dataflirt.com/blog/web-scraping-with-beautifulsoup/).

Seven short scripts, one per topic in the article. Each reads a page of [Brambleport](https://scraping-demo.netlify.app/), DataFlirt's fictional practice store, and prints what it found.

## File tree

```
web-scraping-with-beautifulsoup/
├── common.py                the fetch function every script shares
├── first_soup.py            fetch a product page, build a soup, read three fields
├── parsers.py               html.parser, lxml and html5lib on the same broken HTML, with timings
├── find_vs_select.py        the same questions asked with find / find_all and with select / select_one
├── text_and_attributes.py   .string, get_text(), stripped_strings, attributes, and the None error
├── navigate.py              children, parents and siblings; a <dl>, a headerless table, every link
├── deals.py                 the messy /deals/ page: 26 deals into deals.csv without class names
├── limits.py                a JavaScript-drawn page: zero products in the soup
├── requirements.txt         pinned dependencies
└── README.md
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python first_soup.py
python parsers.py
python find_vs_select.py
python text_and_attributes.py
python navigate.py
python deals.py
python limits.py
```

## What to look for

- `parsers.py`: the built-in `html.parser` nests the second table cell inside the first, so the cells read `['Orvane Go 14$628.00', '$628.00']`. `lxml` and `html5lib` give `['Orvane Go 14', '$628.00']`. On the valid catalog page all three find 12 product cards.
- `find_vs_select.py`: `select("article.product-card .product-card__price .price")` returns 14 prices for 12 products, because two discounted cards hold an old price with the class `price` too. One `select_one` per card returns 12.
- `text_and_attributes.py`: `.price--was` searched on the whole page finds a related product's old price. Searched inside `article.product` it returns `None`, and calling `.get_text()` on that raises `AttributeError`.
- `navigate.py`: `.next_sibling` returns a line break; `find_next_sibling()` returns the next tag.
- `deals.py`: writes `deals.csv` (26 rows) and checks each row: the saving recomputed from the two prices matches the page's "Save" text on all 26.
- `limits.py`: `/catalog/` holds 12 product cards, `/app/` holds 0.

The timings in `parsers.py` change from run to run and from machine to machine. The order (lxml, html.parser, html5lib) held on every run here.

## Limits

- The selectors are written for this practice store. Another website needs its own.
- One request per script, no retries. For paging and saving a whole catalog, see the `how-to-scrape-a-website` folder.
- BeautifulSoup runs no JavaScript. For pages drawn by scripts, see the `how-to-scrape-javascript-websites` folder.

Tested with Python 3.11, requests 2.34.2, beautifulsoup4 4.15.0, lxml 6.2.1 and html5lib 1.1.

## Use responsibly

The practice store is made to be scraped. On any other website, keep your request rate low and collect only pages the website lets automated clients fetch.
