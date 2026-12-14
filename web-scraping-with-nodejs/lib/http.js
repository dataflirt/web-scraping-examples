// One place for every request: a contact address, a timeout, a status check and retries.
export const BASE = 'https://scraping-demo.netlify.app';
const USER_AGENT = 'nodejs-scraping-example/1.0 (you@example.com)'; // put your own contact address here

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export class HttpError extends Error {
  constructor(status, url) {
    super(`HTTP ${status} for ${url}`);
    this.status = status;
  }
}

// Returns the page's HTML. Throws HttpError on a 4xx or 5xx, because fetch itself does not.
export async function fetchHtml(path, { retries = 2, timeoutMs = 15_000 } = {}) {
  const url = new URL(path, BASE).href;
  for (let attempt = 0; ; attempt++) {
    try {
      const response = await fetch(url, {
        headers: { 'user-agent': USER_AGENT },
        signal: AbortSignal.timeout(timeoutMs),
      });
      if (!response.ok) throw new HttpError(response.status, url);
      return await response.text();
    } catch (error) {
      const permanent = error instanceof HttpError && error.status < 500 && error.status !== 429;
      if (permanent || attempt >= retries) throw error;
      await sleep(500 * 2 ** attempt); // 0.5 s, then 1 s
    }
  }
}
