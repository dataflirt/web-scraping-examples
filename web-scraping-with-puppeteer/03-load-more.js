// Click "Load more" until the button is gone. Wait for new cards, never for a fixed time.
import { BASE, withBrowser, readCards } from './lib.js';

const CARDS = '#product-list article.product-card';

await withBrowser(async (browser) => {
  const page = await browser.newPage();
  await page.goto(`${BASE}/new-arrivals/`);

  let clicks = 0;
  while ((await page.$('button#load-more')) && clicks < 50) {
    const before = await page.$$eval(CARDS, (cards) => cards.length);
    await page.click('button#load-more');
    await page.waitForFunction(
      (selector, count) => document.querySelectorAll(selector).length > count,
      {}, CARDS, before);
    clicks += 1;
  }

  const rows = await page.$$eval(CARDS, readCards);
  const total = await page.$eval('#load-more-status', (el) => Number(el.dataset.total));
  console.log(`${clicks} clicks, ${rows.length} rows, page says ${total}`);
});
