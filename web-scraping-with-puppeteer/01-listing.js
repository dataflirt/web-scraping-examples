// A JavaScript-only listing: wait for the page's own "ready" signal, then read the cards.
import { BASE, withBrowser, readCards } from './lib.js';

await withBrowser(async (browser) => {
  const page = await browser.newPage();
  await page.goto(`${BASE}/app/`);

  const early = await page.$$eval('#app .product-card', (cards) => cards.length);
  console.log('cards right after goto:', early);

  await page.waitForSelector('#app[data-loaded="true"]');
  const rows = await page.$$eval('#app .product-card', readCards);

  console.log('cards after waiting:', rows.length);
  console.log(rows[0]);
});
