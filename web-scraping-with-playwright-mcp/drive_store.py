"""Drive the Playwright MCP server from a small Python MCP client.

The script plays the part an AI client normally plays: it starts the server,
lists its tools and calls them one by one on the Brambleport practice store.
It prints what each call returned and how many characters came back,
because every character a tool returns lands in the model's context.
"""
import asyncio
import json
import re
import sys
import tempfile
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

STORE = "https://scraping-demo.netlify.app"
SERVER = ["npx", "-y", "@playwright/mcp@0.0.87", "--headless", "--isolated", "--codegen", "python"]
SERVER += sys.argv[1:]  # extra server flags, for example: --browser chromium

CARDS_JS = """() => [...document.querySelectorAll('#app-grid article.product-card')].map(c => ({
  sku: c.querySelector('a').href.split('sku=')[1],
  name: c.querySelector('h2').innerText,
  price: c.querySelector('.product-card__price').innerText }))"""

TABLE_JS = """() => [...document.querySelectorAll('table tbody tr')].map(tr =>
  [...tr.cells].map(td => td.innerText.trim()))"""


class Session:
    """Wraps an MCP client session and keeps a log of every tool call."""

    def __init__(self, mcp):
        self.mcp, self.calls, self.chars, self.code = mcp, 0, 0, []

    async def call(self, tool, args=None):
        start = time.perf_counter()
        result = await self.mcp.call_tool(tool, args or {})
        seconds = time.perf_counter() - start
        text = "\n".join(c.text for c in result.content if c.type == "text")
        self.calls += 1
        self.chars += len(text)
        # The server reports the Playwright code it ran for each call.
        self.code += re.findall(r"### Ran Playwright code\n```\w*\n(.*?)\n```", text, re.S)
        if result.is_error:
            print(f"  {tool}: ERROR {text.splitlines()[-1][:120]}")
        return text, seconds


def section(title):
    print(f"\n== {title}")


def result_json(text):
    """Pull the JSON value out of a '### Result' block."""
    return json.loads(text.split("### Result\n", 1)[1].split("\n###", 1)[0])


def ref_of(snapshot, pattern):
    match = re.search(pattern + r" \[ref=(\w+)\]", snapshot)
    return match.group(1) if match else None


async def main():
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="pw-mcp-") as workspace:  # the server's files go here
        await run(StdioServerParameters(command=SERVER[0], args=SERVER[1:], cwd=workspace), start)


async def run(params, start):
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as mcp:
            await mcp.initialize()
            s = Session(mcp)

            section("1. What the server offers")
            tools = (await mcp.list_tools()).tools
            listing = json.dumps([t.model_dump(mode="json") for t in tools])
            print(f"  {len(tools)} tools, tool list is {len(listing):,} characters")
            print("  " + ", ".join(t.name for t in tools))

            section("2. Open the JavaScript listing")
            text, secs = await s.call("browser_navigate", {"url": STORE + "/app/"})
            print(f"  browser_navigate: {secs:.2f} s, {len(text)} characters back")
            snap, _ = await s.call("browser_snapshot")
            print(f"  snapshot at once: {snap.count('- article ')} cards, "
                  f"'Loading products' shown: {'Loading products' in snap}")
            _, secs = await s.call("browser_wait_for", {"text": "Showing 1 to 12"})
            snap, _ = await s.call("browser_snapshot")
            print(f"  after browser_wait_for ({secs:.2f} s): {snap.count('- article ')} cards, "
                  f"{len(snap):,} characters")
            found, _ = await s.call("browser_find", {"text": "Studio"})
            print(f"  browser_find 'Studio': {found.splitlines()[1]}, {len(found):,} characters")

            section("3. Read all 10 pages from snapshots")
            pages, rows, chars, t0 = 1, snap.count("- article "), len(snap), time.perf_counter()
            stale = ref_of(snap, r'button "Next"')
            while (ref := ref_of(snap, r'button "Next"')) and pages < 10:
                await s.call("browser_click", {"element": "Next button", "target": ref})
                first = pages * 12 + 1
                await s.call("browser_wait_for", {"text": f"Showing {first} to {first + 11}"})
                snap, _ = await s.call("browser_snapshot")
                pages, rows, chars = pages + 1, rows + snap.count("- article "), chars + len(snap)
            print(f"  {pages} pages, {rows} product cards, {chars:,} characters of snapshots, "
                  f"{time.perf_counter() - t0:.1f} s")
            text, _ = await s.call("browser_evaluate", {"function": CARDS_JS})
            cards = result_json(text)
            print(f"  browser_evaluate on the last page: {len(cards)} rows in {len(text):,} characters")
            print(f"  first row: {cards[0]}")
            text, _ = await s.call("browser_click", {"element": "Next button", "target": stale})
            print(f"  click with a ref from page 1: error={'not found' in text.lower() or 'stale' in text.lower()}")

            section("4. Find the JSON behind the page")
            await s.call("browser_navigate", {"url": STORE + "/app/"})
            await s.call("browser_wait_for", {"text": "Showing 1 to 12"})
            listing, _ = await s.call("browser_network_requests", {"filter": "/api/"})
            line = next(l for l in listing.splitlines() if "/api/" in l)
            print(f"  browser_network_requests: {line.strip()}")
            index = int(line.split(".")[0])
            body, _ = await s.call("browser_network_request", {"index": index, "part": "response-body"})
            feed = json.loads(body[body.index("{"):body.rindex("}") + 1])
            items = next(v for v in feed.values() if isinstance(v, list))
            print(f"  response body: {len(body):,} characters, keys {list(feed)}, {len(items)} products")

            section("5. A table drawn by JavaScript")
            await s.call("browser_navigate", {"url": STORE + "/compare/mice/"})
            await s.call("browser_wait_for", {"text": "Sensor"})
            text, _ = await s.call("browser_evaluate", {"function": TABLE_JS})
            table = result_json(text)
            print(f"  {len(table)} rows, first: {table[0]}")

            await s.call("browser_close")
            section("Session totals")
            print(f"  {s.calls} tool calls, {s.chars:,} characters returned, "
                  f"{time.perf_counter() - start:.1f} s")
            print(f"  Playwright code the server reported: {len(s.code)} blocks, first five:")
            for block in s.code[:5]:
                print("    " + block.replace("\n", "\n    "))


asyncio.run(main())
