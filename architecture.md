# AI Auto-Engineer Architecture

## 1. System Overview
The **AI Auto-Engineer** is a tool that allows users to control a web browser using natural language. It translates user intents (e.g., "Buy me an iPhone") into reliable, self-healing Playwright scripts.

### High-Level Components
```mermaid
graph TD
    User[User] -->|Natural Language| UI[Streamlit Frontend]
    UI -->|Prompt + Context| LLM[Google Gemini 2.0 Brain]
    LLM -->|Python Code| Tools[Browser Tools Layer]
    Tools -->|CDP Connection| Browser[Persistent Chrome Process]
    Browser -->|Automation| Web[Target Website]
```

## 2. Core Modules

### Frontend (`ui/`)
*   **`app.py`**: The entry point. A Streamlit application that handles:
    *   Chat interface.
    *   Maintaining message history.
    *   Executing tools asynchronously.
    *   Displaying screenshots and logs.

### AI Brain (`server/llm_service.py`)
*   **Gemini Integration**: Connects to Google's Gemini 2.0 Flash model.
*   **System Prompt**: Contains the "personality" and strict engineering guidelines (e.g., "Use try/except", "Handle popups").
*   **Tool Definitions**: Exposes functions like `run_script`, `analyze_page` to the LLM.

### Execution Layer (`server/tools/`)
*   **`browser_tools.py`**:
    *   **BrowserManager**: Singleton class that manages the connection to Chrome.
    *   **Smart Connection**: Detects if the Streamlit event loop has changed (browser disconnects) and automatically re-connects to the persistent browser (Port 9222).
    *   **Tools**:
        *   `run_script(code)`: Executes generated Playwright code.
        *   `analyze_page()`: Dumps HTML for debugging.
        *   `capture_screenshot()`: Takes snapshots for the UI.

### Persistent Browser (`server/launch_browser.py`)
*   A standalone script that launches Chromium with `--remote-debugging-port=9222`.
*   **Why?**: Decouples the browser process from the UI process. This allows the user to restart the Streamlit app without closing the browser tabs.

## 3. Project Structure

```text
AIEngineerr/
├── .env                # API Keys (GEMINI_API_KEY)
├── requirements.txt    # Dependencies
├── server/
│   ├── launch_browser.py   # RUN THIS FIRST (Background Browser)
│   ├── llm_service.py      # AI Configuration
│   ├── mcp_server.py       # (Legacy/Alternative) FastMCP entry
│   └── tools/
│       ├── browser_tools.py # Core Playwright Logic
│       └── check_models.py  # Utility
└── ui/
    └── app.py              # RUN THIS SECOND (Frontend)
```

## 4. Key Workflows for Developers

### How it understands interactions
1.  **Context**: The LLM is stateless, but we pass the chat history.
2.  **State**: The *Browser* maintains the state (cookies, URL).
3.  **Execution**:
    *   User: "Search X"
    *   LLM: Generates `await page.fill(...)`
    *   App: Runs `exec()` on that code against the existing `page` object.

### Debugging & Self-Healing
*   **Try/Except**: The System Prompt forces the AI to wrap risky code in try/catch blocks.
*   **Visual Debug**: If a script fails, the AI often calls `analyze_page` to "see" the raw HTML and figure out why (e.g., specific ID missing).

## 5. Getting Started for New Members
1.  **Install**: `pip install -r requirements.txt`
2.  **Config**: Create `.env` with `GEMINI_API_KEY`.
3.  **Run Browser**: `python server/launch_browser.py` (Keep this terminal open).
4.  **Run App**: `.venv\Scripts\streamlit run ui/app.py` (In a new terminal).
