import asyncio
from typing import TypedDict
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, START, END

# 1. Configuration for our Custom Remote MCP Server
server_config = {
    "weather_remote": {
        "url": "http://localhost:8000/sse",  # Connecting via SSE exactly like a real remote server!
        "transport": "sse"                   # Using SSE transport this time
    }
}

# 2. Define the State for LangGraph
class GraphState(TypedDict):
    location: str
    weather_result: str

# 3. Create the LangGraph Node (No LLM, just raw Tool invocation)
async def call_weather_tool(state: GraphState):
    print("🤖 Node executed: Connecting to Custom MCP Server over SSE...")
    
    # Notice we don't need authentication headers here!
    client = MultiServerMCPClient(server_config)
    tools = await client.get_tools()
    
    # Find the specific 'get_weather' tool
    weather_tool = next((t for t in tools if t.name == "get_weather"), None)
    
    if not weather_tool:
        return {"weather_result": "Error: 'get_weather' tool not found on the server."}
    
    print(f"🔧 Found tool: {weather_tool.name}")
    print(f"📥 Calling tool with location: {state.get('location')}")
    
    # Invoke the tool directly using standard LangChain methods (.ainvoke)
    # We pass the input that the tool expects (location)
    result = await weather_tool.ainvoke({"location": state.get("location")})
    
    return {"weather_result": str(result)}

async def main():
    # 4. Build the LangGraph
    workflow = StateGraph(GraphState)
    
    # Add our single node and edges
    workflow.add_node("execute_tool", call_weather_tool)
    workflow.add_edge(START, "execute_tool")
    workflow.add_edge("execute_tool", END)
    
    # Compile the graph
    app = workflow.compile()
    print("🚀 Starting LangGraph execution...")
    
    # 5. Run the graph with an initial location!
    initial_state = {"location": "San Francisco, CA"}
    result = await app.ainvoke(initial_state)
    
    print("\n" + "=" * 50)
    print("🎉 LANGGRAPH EXECUTION COMPLETED")
    print("=" * 50)
    print(f"Result for {initial_state['location']}:\n")
    print(result.get("weather_result"))

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    asyncio.run(main())
