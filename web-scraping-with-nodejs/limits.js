// 5. Cheerio parses HTML. It runs no scripts, so a page drawn by JavaScript comes back empty.
import * as cheerio from 'cheerio';
import { fetchHtml } from './lib/http.js';

const server = cheerio.load(await fetchHtml('/catalog/'));
const scriptDrawn = cheerio.load(await fetchHtml('/app/'));

console.log('/catalog/ product cards:', server('article.product-card').length);
console.log('/app/     product cards:', scriptDrawn('article.product-card').length);
console.log('/app/     container:', scriptDrawn.html('#app'));
