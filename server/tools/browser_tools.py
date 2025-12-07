import base64
import os
import asyncio
import io
import contextlib
import textwrap
from playwright.async_api import async_playwright

# Global singleton for browser management
class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self._lock = asyncio.Lock()
        self._loop = None

    async def get_page(self):
        current_loop = asyncio.get_running_loop()
        
        # If loop changed (or first time), restart everything to attach to new loop
        # For CDP: we just need to re-connect to the existing browser
        if self._loop and self._loop != current_loop:
            print("Event loop changed. Re-connecting to persistent browser...")
            # Cleanup old objects (they are bound to old loop)
            self.page = None
            self.context = None
            self.browser = None
            self.playwright = None
            self._loop = current_loop
        
        if not self._loop:
            self._loop = current_loop

        async with self._lock:
            if not self.page:
                try:
                    self.playwright = await async_playwright().start()
                    
                    try:
                        # Try connecting to existing browser
                        print("Connecting to persistent browser at localhost:9222...")
                        self.browser = await self.playwright.chromium.connect_over_cdp("http://localhost:9222")
                        # Use the default context or create new one?
                        # Using default context allows sharing state with the manually opened window
                        if not self.browser.contexts:
                             self.context = await self.browser.new_context()
                        else:
                             self.context = self.browser.contexts[0]
                             
                        # Reuse existing pages if possible
                        if not self.context.pages:
                            self.page = await self.context.new_page()
                        else:
                            # Use the last active page (often the one user looks at)
                            self.page = self.context.pages[-1]
                            
                    except Exception as e:
                        print(f"Failed to connect to persistent browser: {e}. Falling back to launch.")
                        # Launch in non-headless mode for demo purposes
                        self.browser = await self.playwright.chromium.launch(headless=False)
                        self.context = await self.browser.new_context()
                        self.page = await self.context.new_page()

                except Exception as e:
                    print(f"Failed to start browser: {e}")
                    raise e
            return self.page

    async def stop(self):
        async with self._lock:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            
            self.page = None
            self.context = None
            self.browser = None
            self.playwright = None

# Create a singleton instance
browser_manager = BrowserManager()

async def run_script(code: str) -> str:
    """
    Executes a Playwright script. 
    The script should be a valid Python code block using 'await'.
    It has access to a global variable 'page' which is the Playwright Page object.
    """
    try:
        page = await browser_manager.get_page()
        
        # Prepare execution environment
        # We wrap the user code in an async function to allow 'await'
        wrapped_code = f"""
async def _user_action(page, browser_manager):
{textwrap.indent(code, '    ')}
"""
        local_env = {}
        # Execute the definition of the function
        exec(wrapped_code, {}, local_env)
        
        # Get the function
        _user_action = local_env['_user_action']
        
        # Capture stdout
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            # Await the user function
            await _user_action(page, browser_manager)
        
        output = f.getvalue()
        return f"Script executed successfully.\nOutput: {output}"
    except Exception as e:
        # If something breaks, try to reset the browser for next time
        # await browser_manager.stop() 
        return f"Error executing script: {str(e)}"

async def analyze_page() -> str:
    """
    Returns the current HTML content of the page.
    """
    try:
        page = await browser_manager.get_page()
        return await page.content()
    except Exception as e:
        return f"Error analyzing page: {str(e)}"

async def capture_screenshot() -> str:
    """
    Captures a screenshot of the current page and returns it as a base64 string.
    """
    try:
        page = await browser_manager.get_page()
        screenshot_bytes = await page.screenshot()
        return base64.b64encode(screenshot_bytes).decode('utf-8')
    except Exception as e:
        return f"Error capturing screenshot: {str(e)}"
