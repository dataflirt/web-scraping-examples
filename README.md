# Web scraping examples by DataFlirt

Runnable code that goes with the tutorials on the [DataFlirt blog](https://dataflirt.com/blog/).

Each folder belongs to one article and is named after that article's URL. For example, the folder `web-scraping-with-python-using-beautiful-soup/` holds the code for `dataflirt.com/blog/web-scraping-with-python-using-beautiful-soup/`.

## What's in each folder

- The complete code, in the same file layout the article uses
- Pinned dependencies (`requirements.txt` or `package.json`)
- A README with what the code does, how to run it, and a link back to the article

## Running an example

```bash
cd <folder>
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Each folder's README has the exact commands.

## Use responsibly

These examples are for learning. Respect each website's terms of service and robots.txt, keep request rates low, and never collect personal data without a lawful basis.

## Need data at scale?

[DataFlirt](https://dataflirt.com/) builds and runs managed web scraping pipelines.
