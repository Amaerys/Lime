import asyncio, sys
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 760})
        await pg.goto('file://' + sys.argv[1]); await pg.screenshot(path=sys.argv[2], full_page=True); await b.close()
asyncio.run(m())
