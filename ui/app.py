import streamlit as st
import base64
import time
import sys
import os
import asyncio

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from server.llm_service import chat_with_llm
from server.tools.browser_tools import run_script, analyze_page, capture_screenshot

st.set_page_config(page_title="AI Auto-Engineer", layout="wide")

st.title("🤖 AI Auto-Engineer")
st.markdown("### Your automated browser assistant")

# Session state initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

if "screenshots" not in st.session_state:
    st.session_state.screenshots = []

# Sidebar for controls/status
with st.sidebar:
    st.header("Status")
    if st.button("Reset Browser Session"):
        st.session_state.messages = []
        st.session_state.screenshots = []
        # In a real app we might call browser_manager.stop() here
        st.success("Session reset.")

    st.header("Screenshots")
    for img_data in st.session_state.screenshots:
        st.image(base64.b64decode(img_data), use_container_width=True)

# Main chat interface
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "image" in message:
            st.image(base64.b64decode(message["image"]))

# Input handling
if prompt := st.chat_input("What do you want to do?"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call AI
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            # Prepare history for LLM
            # Converting streamlit session format to Anthropic format
            llm_messages = []
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    llm_messages.append({"role": "user", "content": msg["content"]})
                else:
                    # Assistant messages might need care if they had tool calls
                    # For simplicity in this demo, accessing content string
                    llm_messages.append({"role": "assistant", "content": msg["content"]})
            
            # Send to LLM
            # Note: valid messages for Anthropic are slightly more complex with tool_use
            # This is a simplified "Text-Only" or "Mock" integration for the UI skeleton
            # Real tool use parsing happens below
            
            response = chat_with_llm(llm_messages)
            
            # Helper to handle tool use response
            # Gemini Response Handling
            if hasattr(response, 'parts'):
                final_text = ""
                for part in response.parts:
                    if fn := part.function_call:
                        tool_name = fn.name
                        # Gemini arguments are a dictionary-like object (MapMap)
                        tool_input = dict(fn.args)
                        
                        st.info(f"🛠 Executing Tool: `{tool_name}`")
                        
                        # Async execution helper
                        async def run_tool(name, input_data):
                            if name == "run_script":
                                code = input_data.get("code")
                                st.code(code, language="python")
                                return await run_script(code)
                            elif name == "analyze_page":
                                res = await analyze_page()
                                st.text(f"DOM Snippet: {res[:200]}...")
                                return res
                            elif name == "capture_screenshot":
                                result_b64 = await capture_screenshot()
                                if not result_b64.startswith("Error"):
                                    st.session_state.screenshots.append(result_b64)
                                    st.image(base64.b64decode(result_b64))
                                    return "Screenshot captured successfully."
                                else:
                                    return result_b64
                            return "Unknown tool"

                        # Run the async tool in the current event loop (setup by app.py's policy)
                        try:
                            # Streamlit seems to play nicer if we use a new loop or the current one carefully
                            # Since we have the Proactor policy, let's try getting the loop
                            loop = asyncio.get_event_loop()
                            result = loop.run_until_complete(run_tool(tool_name, tool_input))
                        except Exception as e:
                            # Fallback if loop issues
                             result = asyncio.run(run_tool(tool_name, tool_input))

                        # Display result
                        if str(result).startswith("Error"):
                            st.error(f"❌ Tool Execution Failed")
                            with st.expander("Full Error Log", expanded=True):
                                st.code(str(result), language="text")
                        else:
                            st.success("Tool Executed Successfully")
                            with st.expander("Show Output", expanded=False):
                                st.code(str(result), language="text")

                        final_text += f"\n\nTool '{tool_name}' Output: {str(result)}"
                    
                    if text := part.text:
                        final_text += text
                        st.markdown(text)

                st.session_state.messages.append({"role": "assistant", "content": final_text})
            else:
                st.error(f"Unexpected response format: {response}")
