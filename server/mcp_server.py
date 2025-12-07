from mcp.server.fastmcp import FastMCP
from server.tools.browser_tools import run_script, analyze_page, capture_screenshot

# Initialize FastMCP server
# We name it "Auto-Engineer"
mcp = FastMCP("Auto-Engineer")

# Register tools explicitly
mcp.add_tool(run_script)
mcp.add_tool(analyze_page)
mcp.add_tool(capture_screenshot)

if __name__ == "__main__":
    # Run the server
    mcp.run()
