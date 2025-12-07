import os
import google.generativeai as genai
from google.generativeai.types import FunctionDeclaration, Tool
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini
# Expects GEMINI_API_KEY in environment variables
api_key = os.environ.get("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
else:
    print("Warning: GEMINI_API_KEY not set.")

# Tool Definitions for Gemini
def run_script(code: str):
    """Execute a Python script using Playwright to control the browser."""
    # This is a placeholder for the signature used by Gemini
    pass

def analyze_page():
    """Get the current HTML content of the page to understand the DOM structure."""
    pass

def capture_screenshot():
    """Capture a screenshot of the current page for visual context."""
    pass

# We need to act as a proxy between Gemini and the actual tool implementations
# For the Gemini SDK, we can define tools as a list of functions or FunctionDeclarations.
# Using function references is easiest with the Python SDK.

tools_list = [run_script, analyze_page, capture_screenshot]

SYSTEM_PROMPT = """
You are an AI Auto-Engineer, an expert in browser automation using Playwright.
Your goal is to help the user achieve their task on the web by writing and executing Playwright code.

You can use standard Playwright methods.
You are running in a **PERSISTENT BROWSER SESSION**. 
Before doing anything, check accessing `page.url` to see where you are.
If the user says "Order this", assume you are already on the product page.
If the user says "Search X", and you are already on Tiki, just use the search bar; don't `goto` home unless necessary.

GUIDELINES:
1. CHAIN ACTIONS: If the user asks to "Search for X", you must:
   a. Go to the URL.
   b. Wait for the selector.
   c. Fill the input.
   d. Click search/Press Enter.
   ALL in a SINGLE `run_script` call. Do NOT stop after page.goto().
2. WRITE ROBUST CODE: 
   - Prefer `page.get_by_role()`, `page.get_by_placeholder()`, `page.get_by_text()` over CSS/XPath if possible.
   - Example: `await page.get_by_placeholder("Tìm kiếm").fill("keyboard")` is better than `input[name='q']`.
   - If using CSS, keep it simple: `input[name='q']` is better than long chains like `div > div > input`.
3. HANDLE POPUPS/BANNERS:
   - E-commerce sites (Tiki, Shopee) often show popups on load.
   - CHECK for close buttons (e.g., `button[aria-label="Close"]`, `img[alt="close"]`, or just text "X" / "Đóng") before starting your main task.
   - If an action fails/timeouts, use `analyze_page` to check if a popup is blocking the view.
   - If an action fails/timeouts, use `analyze_page` to check if a popup is blocking the view.
   - Try to close it: `await page.locator("selector_for_close").click()` and then retry.
4. FLAKINESS PREVENION (Universal Rules):
   - **Navigation**: Sites like FPT Shop/Tiki have heavy ads. Use `await page.goto(url, wait_until='domcontentloaded')` to avoid waiting for every tracker to load.
   - **Generic Search**: If you don't know the site, try these selectors in order:
     1. `input[type='search']`
     2. `input[aria-label*='Search']` or `input[aria-label*='Tìm']`
     3. `input[placeholder*='Search']` or `input[placeholder*='Tìm']`
     4. `button[aria-label*='Search']`
   - **SELF-DIAGNOSIS (CRITICAL)**: Always wrap critical steps in `try/except`.
     ```python
     try:
         await page.locator("specific_id").click(timeout=3000)
     except:
         print("Specific ID failed, trying generic...")
         # Fallback
         await page.get_by_placeholder("Tìm kiếm").click()
     ```
   - If a step completely fails, print the HTML around the area to debug:
     `print(await page.locator("header").inner_html())`
5. SYNTAX RULES:
   - `locator.first` and `locator.last` are PROPERTIES, not methods. Use `locator.first.click()`, NOT `locator.first().click()`.
   - Always use `await` for actions.
   - Use `page.locator(selector)` instead of `page.query_selector(selector)`.
6. HANDLE ERRORS: If a step fails, investigate (the tool will return the error).
7. DO NOT define `page` or `playwright` or `browser` in your script. They are pre-defined.
8. If you need to wait, use `await page.wait_for_timeout` or `await page.wait_for_selector`.
"""

def chat_with_llm(messages: List[Dict[str, Any]]) -> Any:
    """
    Sends messages to Gemini and handles tool calling flow.
    Returns the response content or tool calls.
    """
    if not api_key:
        return "Error: GEMINI_API_KEY not set."

    try:
        model = genai.GenerativeModel(
            'gemini-2.0-flash', # Updated to available model
            tools=tools_list,
            system_instruction=SYSTEM_PROMPT
        )

        # Convert simple message history to Gemini ChatHistory format
        # Gemini expects 'user' or 'model' roles.
        # Our internal format is 'user' and 'assistant'.
        history = []
        for msg in messages[:-1]: # All except the last one which is the new prompt
            role = "user" if msg["role"] == "user" else "model"
            
            # Simplified history handling: text only for history
            # In a real robust app, we should reconstruct FunctionCall/FunctionResponse parts properly
            history.append({"role": role, "parts": [msg["content"]]})

        chat = model.start_chat(history=history)
        
        last_message = messages[-1]
        response = chat.send_message(last_message["content"])
        
        return response
    except Exception as e:
        return f"Error calling LLM: {str(e)}"
