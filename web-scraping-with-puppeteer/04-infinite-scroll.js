// Infinite scroll: scroll, wait for more cards or for the page's end marker, repeat.
import { BASE, withBrowser, readCards } from './lib.js';

const CARDS = '#product-list article.product-card';
const END = '#scroll-status.scroll-status--end';

await withBrowser(async (browser) => {
  const page = await browser.newPage();
  await page.goto(`${BASE}/bestsellers/`);

  let scrolls = 0;
  while (!(await page.$(END)) && scrolls < 50) {
    const before = await page.$$eval(CARDS, (cards) => cards.length);
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForFunction(
      (selector, count, end) =>
        document.querySelectorAll(selector).length > count || document.querySelector(end),
      {}, CARDS, before, END);
    scrolls += 1;
  }

  const rows = await page.$$eval(CARDS, readCards);
  const status = await page.$eval('#scroll-status', (el) => el.textContent.trim());
  console.log(`${scrolls} scrolls, ${rows.length} rows`);
  console.log('page says:', status);
});
