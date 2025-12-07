from server.tools.browser_tools import run_script, browser_manager

print("Testing Playwright setup...")
try:
    code = """
page.goto('https://example.com')
print("Page title:", page.title())
"""
    result = run_script(code)
    print("Result:", result)
    
    browser_manager.stop()
    print("Test Complete.")
except Exception as e:
    print("Test Failed:", e)
