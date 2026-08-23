import os 
from dotenv import load_dotenv
import asyncio
from typing import TypedDict
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, START, END

# 1. Configuration for Remote MCP Server
load_dotenv()
headers = {
    "Authorization": f"Bearer {os.getenv('GITHUB_TOKEN')}"
}
server_config = {
    "github_remote": {
        "url": "https://api.githubcopilot.com/mcp/",
        "transport": "http",
        "headers": headers
    }
}

# 2. Define the State for LangGraph
class GraphState(TypedDict):
    tool_input: dict
    tool_result: str

# 3. Create the LangGraph Node (No LLM, just raw Tool invocation)
async def call_github_tool(state: GraphState):
    print("🤖 Node executed: Connecting to GitHub MCP to execute tool...")
    
    # Connect and get tools
    client = MultiServerMCPClient(server_config)
    tools = await client.get_tools()
    
    # Find the specific 'get_me' tool (Retrieves the authenticated user's details)
    get_me_tool = next((t for t in tools if t.name == "get_me"), None)
    
    if not get_me_tool:
        return {"tool_result": "Error: 'get_me' tool not found on the server."}
    
    print(f"🔧 Found tool: {get_me_tool.name}")
    print(f"📥 Calling tool with input: {state.get('tool_input', {})}")
    
    # Invoke the tool!
    # Langchain BaseTool accepts inputs natively via .ainvoke()
    result = await get_me_tool.ainvoke(state.get("tool_input", {}))
    
    # The result from an MCP tool via langchain-mcp-adapters is usually a string or a list of content blocks
    return {"tool_result": str(result)}

async def main():
    # 4. Build the LangGraph
    workflow = StateGraph(GraphState)
    
    # Add our single node
    workflow.add_node("execute_tool", call_github_tool)
    
    # Define edges (START -> execute_tool -> END)
    workflow.add_edge(START, "execute_tool")
    workflow.add_edge("execute_tool", END)
    
    # Compile the graph
    app = workflow.compile()
    
    print("🚀 Starting LangGraph execution...")
    
    # 5. Run the graph with an initial state
    # 'get_me' usually takes no arguments, so we pass an empty dict
    initial_state = {"tool_input": {}}
    
    result = await app.ainvoke(initial_state)
    
    print("\n" + "=" * 50)
    print("🎉 LANGGRAPH EXECUTION COMPLETED")
    print("=" * 50)
    print("Result from Tool:\n")
    print(result.get("tool_result"))

if __name__ == "__main__":
    # Ensure UTF-8 output formatting for terminal logs
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    asyncio.run(main())
