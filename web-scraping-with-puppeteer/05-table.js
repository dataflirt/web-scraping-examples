// A table drawn by JavaScript: wait for it, then turn each row into an object keyed by its header.
import { BASE, withBrowser } from './lib.js';

await withBrowser(async (browser) => {
  const page = await browser.newPage();
  await page.goto(`${BASE}/compare/mice/`);
  await page.waitForSelector('#mice-compare[data-loaded="true"]');

  const rows = await page.evaluate(() => {
    const table = document.querySelector('table#mice-table');
    const headers = [...table.querySelectorAll('thead th')].map((th) => th.textContent.trim());
    return [...table.querySelectorAll('tbody tr')].map((tr) => {
      const cells = [...tr.children].map((cell) => cell.textContent.trim());
      return Object.fromEntries(headers.map((header, i) => [header, cells[i]]));
    });
  });

  console.log(`${rows.length} rows, ${Object.keys(rows[0]).length} columns`);
  console.log(rows[0]);
});
