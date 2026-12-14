// 2. Cheerio: load HTML once, then query it with CSS selectors.
import * as cheerio from 'cheerio';
import { fetchHtml } from './lib/http.js';

const $ = cheerio.load(await fetchHtml('/catalog/'));

console.log('title:', $('title').text());
console.log('cards:', $('article.product-card').length);

// .text() joins every match. .first() or .eq(n) picks one.
console.log('all titles joined:', $('.product-card__title').text().slice(0, 40) + '...');
console.log('first title:', $('.product-card__title').first().text());

// Inside a callback you get a plain node. Wrap it with $() to query it.
const products = $('article.product-card')
  .map((i, el) => {
    const card = $(el);
    return {
      sku: card.attr('data-sku'),
      name: card.find('.product-card__title').text().trim(),
      price: Number(card.attr('data-price')),
      inStock: card.attr('data-in-stock') === 'true',
      url: card.find('a.product-card__link').attr('href'),
    };
  })
  .get(); // .map() returns a Cheerio object; .get() turns it into an array

console.log('products:', products.length);
console.log(products[0]);

// Nothing throws on a miss. A missing attribute is undefined; a missing element gives an empty string.
const first = $('article.product-card').first();
console.log('attribute as written:', JSON.stringify(first.attr('data-price')));
console.log('missing attribute:', first.attr('data-sale'), '| missing element:', $('.nope').length, JSON.stringify($('.nope').text()));

// The same rows with extract(): describe the shape, get the objects.
const { items } = $.extract({
  items: [{
    selector: 'article.product-card',
    value: { sku: { selector: ':scope', value: 'data-sku' }, name: '.product-card__title', stock: '.product-card__stock' },
  }],
});
console.log('extract():', items.length, items[1]);
