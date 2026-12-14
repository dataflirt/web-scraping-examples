// 1. The built-in fetch: what it returns, and the two things it does not do for you.
import { BASE, fetchHtml } from './lib/http.js';

console.log('node', process.version);

const response = await fetch(`${BASE}/catalog/`);
const html = await response.text();
console.log('status:', response.status, '| ok:', response.ok, '| type:', response.headers.get('content-type'));
console.log('html:', typeof html, 'of', html.length, 'characters');

// A page that does not exist. fetch resolves; it does not throw.
const missing = await fetch(`${BASE}/catalog/?page=11`);
console.log('page 11 -> status:', missing.status, '| ok:', missing.ok, '| threw: no');

// A slow server. fetch has no timeout unless you pass a signal.
try {
  await fetch(`${BASE}/catalog/`, { signal: AbortSignal.timeout(1) });
} catch (error) {
  console.log('1 ms timeout ->', error.name);
}

// The wrapper in lib/http.js turns a bad status into an error you cannot miss.
try {
  await fetchHtml('/catalog/?page=11');
} catch (error) {
  console.log('fetchHtml ->', error.message);
}
