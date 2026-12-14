// 4. The whole job: 10 catalog pages -> 120 product pages -> products.jsonl and products.csv.
import { createWriteStream } from 'node:fs';
import { once } from 'node:events';
import { finished } from 'node:stream/promises';
import * as cheerio from 'cheerio';
import { stringify } from 'csv-stringify';
import pLimit from 'p-limit';
import { fetchHtml } from './lib/http.js';

const limit = pLimit(4); // at most four requests open at any moment
const started = performance.now();

// Step 1: read the page count from page 1, then collect every product link.
const first = cheerio.load(await fetchHtml('/catalog/'));
const totalPages = Number(first('nav.pagination').attr('data-total-pages'));
const expected = Number(first('.results-count__total').text());

const linkLists = await Promise.all(
  Array.from({ length: totalPages }, (_, i) =>
    limit(async () => {
      const $ = i === 0 ? first : cheerio.load(await fetchHtml(`/catalog/?page=${i + 1}`));
      return $('a.product-card__link').map((_, a) => $(a).attr('href')).get();
    }),
  ),
);
const links = [...new Set(linkLists.flat())];
console.log(`catalog: ${totalPages} pages, ${links.length} product links (the page says ${expected})`);

// Step 2: one product page -> one record. The page carries its own JSON, so read that first.
function parseProduct(html, url) {
  const $ = cheerio.load(html);
  const ld = JSON.parse($('script#product-jsonld').text());
  const specs = Object.fromEntries(
    $('table#specs tr').map((_, tr) => [[$(tr).find('td').eq(0).text(), $(tr).find('td').eq(1).text()]]).get(),
  );
  return {
    sku: ld.sku,
    name: ld.name,
    brand: ld.brand.name,
    price: Number(ld.offers.price),
    currency: ld.offers.priceCurrency,
    in_stock: ld.offers.availability.endsWith('InStock'),
    rating: ld.aggregateRating ? Number(ld.aggregateRating.ratingValue) : null,
    reviews: $('#reviews article.review').length,
    warranty: specs.Warranty ?? null,
    url,
  };
}

// Step 3: two output streams. Each record is written the moment its page is parsed.
const jsonl = createWriteStream('products.jsonl');
const csv = stringify({ header: true, cast: { boolean: (value) => String(value) } });
csv.pipe(createWriteStream('products.csv'));

async function write(stream, chunk) {
  if (!stream.write(chunk)) await once(stream, 'drain'); // wait when the stream's buffer is full
}

let done = 0;
const failures = [];
await Promise.all(
  links.map((url) =>
    limit(async () => {
      try {
        const record = parseProduct(await fetchHtml(url), url);
        await write(jsonl, JSON.stringify(record) + '\n');
        await write(csv, record);
        if (++done % 40 === 0) console.log(`  ${done} products written`);
      } catch (error) {
        failures.push({ url, reason: error.message });
      }
    }),
  ),
);

jsonl.end();
csv.end();
await Promise.all([finished(jsonl), finished(csv)]);

const seconds = ((performance.now() - started) / 1000).toFixed(1);
console.log(`done: ${done} records, ${failures.length} failures, ${totalPages + links.length - 1} requests, ${seconds} s`);
