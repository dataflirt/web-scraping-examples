// Read the JSON the page fetches, page after page, by clicking "Next".
import { BASE, withBrowser } from './lib.js';

const isProducts = (response) =>
  response.url().includes('/api/products') && response.status() === 200;

await withBrowser(async (browser) => {
  const page = await browser.newPage();

  // Start listening BEFORE the action that triggers the request.
  const [first] = await Promise.all([
    page.waitForResponse(isProducts),
    page.goto(`${BASE}/app/`),
  ]);
  let data = await first.json();
  const rows = [...data.items];
  let pages = 1;

  while (data.has_more && pages < 50) {
    await page.waitForSelector('button.app-pager__next:not([disabled])');
    const [response] = await Promise.all([
      page.waitForResponse(isProducts),
      page.click('button.app-pager__next'),
    ]);
    data = await response.json();
    rows.push(...data.items);
    pages += 1;
  }

  const unique = new Set(rows.map((row) => row.sku)).size;
  console.log(`${pages} responses, ${rows.length} rows, ${unique} unique, feed says ${data.total}`);
  console.log(Object.keys(rows[0]).join(', '));
});
