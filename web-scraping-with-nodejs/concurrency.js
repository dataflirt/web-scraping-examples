// 3. Ten catalog pages, three ways: one at a time, all at once, and at most three at a time.
import * as cheerio from 'cheerio';
import pLimit from 'p-limit';
import { fetchHtml } from './lib/http.js';

const paths = Array.from({ length: 10 }, (_, i) => `/catalog/?page=${i + 1}`);

let inFlight = 0;
let peak = 0;
async function countCards(path) {
  inFlight++;
  peak = Math.max(peak, inFlight);
  try {
    const $ = cheerio.load(await fetchHtml(path));
    return $('article.product-card').length;
  } finally {
    inFlight--;
  }
}

// Run each strategy five times and report the middle time: single runs on a network are noisy.
async function measure(label, run) {
  const times = [];
  let total = 0;
  peak = 0;
  for (let round = 0; round < 5; round++) {
    const started = performance.now();
    const counts = await run();
    times.push(Math.round(performance.now() - started));
    total = counts.reduce((a, b) => a + b, 0);
  }
  const median = times.sort((a, b) => a - b)[2];
  console.log(`${label.padEnd(22)} median ${String(median).padStart(4)} ms | most requests open at once: ${String(peak).padStart(2)} | products: ${total}`);
}

// Warm-up: fetch every page once, so no run pays for a cold connection or a cold cache.
for (const path of paths) await countCards(path);

await measure('one at a time', async () => {
  const counts = [];
  for (const path of paths) counts.push(await countCards(path));
  return counts;
});

const limit = pLimit(3);
await measure('p-limit(3)', () => Promise.all(paths.map((path) => limit(() => countCards(path)))));

await measure('Promise.all, no limit', () => Promise.all(paths.map((path) => countCards(path))));

// One failure rejects Promise.all and throws the other nine results away. allSettled keeps them.
const mixed = [...paths.slice(0, 3), '/catalog/?page=11'];
try {
  await Promise.all(mixed.map((path) => limit(() => countCards(path))));
} catch (error) {
  console.log('Promise.all with one bad page ->', error.message);
}
const settled = await Promise.allSettled(mixed.map((path) => limit(() => countCards(path))));
console.log('Promise.allSettled ->', settled.map((r) => (r.status === 'fulfilled' ? r.value : `failed (${r.reason.status})`)));
