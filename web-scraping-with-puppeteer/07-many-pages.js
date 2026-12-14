// Scrape many JavaScript-only product pages, a few at a time, and close every page.
import { BASE, withBrowser } from './lib.js';

const SKUS = Array.from({ length: 12 }, (_, i) => `BP-LAP-${String(i + 1).padStart(3, '0')}`);

async function scrapeProduct(browser, sku) {
  const page = await browser.newPage();
  try {
    await page.goto(`${BASE}/app/product/?sku=${sku}`);
    await page.waitForSelector('#app[data-loaded="true"]');
    return await page.evaluate(() => ({
      sku: document.querySelector('article.product').dataset.sku,
      name: document.querySelector('.product__title').textContent.trim(),
      price: Number(document.querySelector('.product__price .price').dataset.price),
      specs: document.querySelectorAll('table#specs tbody tr').length,
    }));
  } finally {
    await page.close();                            // one open page per task, never more
  }
}

// Run `limit` workers. Each takes the next item until the list is empty.
async function runPool(items, limit, task) {
  const results = [];
  let next = 0;
  async function worker() {
    while (next < items.length) {
      const index = next++;
      try {
        results[index] = await task(items[index]);
      } catch (error) {
        results[index] = { failed: items[index], reason: error.message };
      }
    }
  }
  await Promise.all(Array.from({ length: limit }, worker));
  return results;
}

await withBrowser(async (browser) => {
  for (const limit of [1, 3]) {
    const start = Date.now();
    const results = await runPool(SKUS, limit, (sku) => scrapeProduct(browser, sku));
    const ok = results.filter((row) => !row.failed).length;
    const open = (await browser.pages()).length;
    console.log(`${limit} at a time: ${ok} of ${SKUS.length} products in ${((Date.now() - start) / 1000).toFixed(1)} s, pages left open: ${open}`);
  }
  const [first] = await runPool(SKUS.slice(0, 1), 1, (sku) => scrapeProduct(browser, sku));
  console.log(first);
});
