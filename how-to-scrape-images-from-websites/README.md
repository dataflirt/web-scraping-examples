# How to scrape images from websites

Code for the DataFlirt article [How to Scrape Images from Websites & Get Full-Size Files](https://dataflirt.com/blog/how-to-scrape-images-from-websites/).

`scrape_images.py` collects image and video addresses from [Brambleport](https://scraping-demo.netlify.app/), a fictional store that DataFlirt hosts for scraping practice. It then downloads one full-size photo per product, checks each file and writes a manifest.

## What it does

| Function | What it reads | Practice page |
|---|---|---|
| `plain_images()` | `<img src>` and alt text | `/catalog/` |
| `lazy_images()` | `data-src` behind a placeholder | `/c/laptops/` |
| `largest_from_srcset()` | the widest file in a `srcset` | product pages |
| `css_backgrounds()` | `background-image` in style attributes and stylesheets | `/` |
| `product_images()` | every image of one product: main photo, gallery, JSON-LD | product pages |
| `download_image()` | saves a file, reads its real format and size, hashes it | |
| `dhash()`, `hamming()` | a perceptual hash and the distance between two | |
| `videos()` | `<video>` sources and posters, YouTube embed IDs and titles | `/videos/` |

No video is downloaded. For an embedded video the script records the ID, the title and the page.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scrape_images.py          # the tour, plus 12 product photos
python scrape_images.py --all    # all 120 product photos (about 4 minutes)
```

Files go to `output/images/`, named by SKU. `output/manifest.csv` has one row per file: SKU, name, file, format, width, height, bytes, SHA-256, dhash, alt text, address and source page.

## Output

From a run with `--all` on 14 December 2026 (Python 3.13):

```text
== 1. plain <img> on /catalog/
12 images, 12 unique
{'url': 'https://scraping-demo.netlify.app/images/products/bp-lap-001.svg', 'alt': 'Orvane Go 14'}
== 2. lazy images on /c/laptops/
src only: 12 images, 1 unique -> https://scraping-demo.netlify.app/images/placeholder.svg
data-src: 12 images, 12 unique -> https://scraping-demo.netlify.app/images/products/bp-lap-001.svg
== 3. srcset on a product page
src:     /images/products/png/bp-lap-001-640.png
srcset:  [(320.0, '/images/products/png/bp-lap-001-320.png'), (640.0, '/images/products/png/bp-lap-001-640.png'), (960.0, '/images/products/png/bp-lap-001-960.png')]
largest: /images/products/png/bp-lap-001-960.png
== 4. CSS backgrounds on the home page
6 inline: ['https://scraping-demo.netlify.app/images/categories/laptops.svg', 'https://scraping-demo.netlify.app/images/categories/monitors.svg']
2 from stylesheets: ['https://scraping-demo.netlify.app/images/banners/docks.svg', 'https://scraping-demo.netlify.app/images/banners/hero.svg']
== 6. download
120 files, 3472 KB, 113 unique by SHA-256, 91 unique by dhash
same bytes: BP-LAP-007 and BP-LAP-009
same bytes: BP-LAP-024 and BP-LAP-034
same bytes: BP-KEY-004 and BP-KEY-016
same bytes: BP-MOU-005 and BP-MOU-009
same bytes: BP-MOU-007 and BP-MOU-011
same bytes: BP-BAG-003 and BP-BAG-015
same bytes: BP-CHG-007 and BP-CHG-011
{'sku': 'BP-LAP-001', 'file': 'output/images/bp-lap-001.png', 'format': 'PNG', 'width': 960, 'height': 720, 'bytes': 33132, 'content_type': 'image/png'}
sizes: [(960, 720)]
== 6b. the same picture twice
960 vs 640 of one photo: sha equal False | dhash distance 0
two different laptops:    dhash distance 13
category tile vs product scene (SVG): sha equal True | format SVG no pixel size
```

Step 5 prints one product's full record and step 7 prints the videos as JSON.

## Notes

- The script waits one second between requests and names itself in the `User-Agent`. Change that header to your own project and contact page.
- A matching dhash marks a candidate pair. On this store, different products drawn in the same shape share a dhash, because the hash ignores colour. Review pairs before deleting files.
- SVG files are saved without a pixel size. They are text, and Pillow does not open them.
- `largest_from_srcset()` splits on commas. An address that contains a comma needs a fuller parser.
