// Shared by every example: the store's address and a launch helper that always closes the browser.
import puppeteer from 'puppeteer';

export const BASE = 'https://scraping-demo.netlify.app';

export async function withBrowser(work) {
  const browser = await puppeteer.launch();        // headless by default
  try {
    return await work(browser);
  } finally {
    await browser.close();                         // runs even when work() throws
  }
}

// Read every product card on the page. Runs inside the browser.
export function readCards(cards) {
  return cards.map((card) => ({
    sku: card.dataset.sku,
    name: card.querySelector('.product-card__title').textContent.trim(),
    price: Number(card.dataset.price),
  }));
}
