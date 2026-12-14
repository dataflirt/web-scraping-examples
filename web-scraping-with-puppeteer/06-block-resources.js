// Skip images, fonts and media. Compare the same page with and without blocking.
import { BASE, withBrowser, readCards } from './lib.js';

const SKIP = new Set(['image', 'font', 'media']);
const URL = `${BASE}/bestsellers/`;

async function load(browser, block) {
  const page = await browser.newPage();
  await page.setCacheEnabled(false);               // a fair comparison: nothing from cache
  let requests = 0;
  let aborted = 0;
  let bytes = 0;

  await page.setRequestInterception(true);
  page.on('request', (request) => {
    requests += 1;
    if (block && SKIP.has(request.resourceType())) {
      aborted += 1;
      request.abort();
    } else {
      request.continue();                          // every request must be answered
    }
  });
  page.on('response', async (response) => {
    const length = Number(response.headers()['content-length'] || 0);
    bytes += length;
  });

  const start = Date.now();
  await page.goto(URL, { waitUntil: 'networkidle0' });
  const ms = Date.now() - start;
  const rows = await page.$$eval('#product-list article.product-card', readCards);
  await page.close();
  return { requests, aborted, kb: Math.round(bytes / 1024), ms, rows: rows.length };
}

const median = (numbers) => [...numbers].sort((a, b) => a - b)[Math.floor(numbers.length / 2)];

await withBrowser(async (browser) => {
  await load(browser, false);                      // warm-up: opens the connection, not measured
  const runs = { everything: [], blocking: [] };
  for (let round = 0; round < 5; round += 1) {     // alternate, so neither side gets the better moment
    runs.everything.push(await load(browser, false));
    runs.blocking.push(await load(browser, true));
  }
  for (const [name, list] of Object.entries(runs)) {
    const { requests, aborted, kb, rows } = list[0];
    console.log(`${name.padEnd(10)}: ${requests} requests, ${aborted} aborted, ${kb} KB, ${rows} rows, median ${median(list.map((run) => run.ms))} ms`);
  }
});
