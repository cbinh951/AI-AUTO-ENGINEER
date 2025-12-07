import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        # Launch browser with CDP enabled on port 9222
        print("Launching Persistent Browser on port 9222...")
        # Note: We use args to expose remote debugging
        browser = await p.chromium.launch(
            headless=False,
            args=["--remote-debugging-port=9222"]
        )
        print("Browser launched. Keep this window open!")
        
        # Create an initial page so the browser doesn't close immediately if context loop logic differs
        page = await browser.new_page()
        await page.goto("about:blank")
        
        # Keep the process alive
        print("Press Ctrl+C to stop.")
        while True:
            await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("Stopping browser...")
