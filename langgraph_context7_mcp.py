from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph,START,END
import asyncio
import os
from dotenv import load_dotenv
from typing import TypedDict
load_dotenv()
headers = {
    "Authorization": f"Bearer {os.getenv('CONTEXT_7_MCP')}"
}
server_config = {
    "context_7_MCP":{
        "url":"https://mcp.context7.com/mcp",
        "transport":"http",
        "headers": headers
    }
}

class COntext7State(TypedDict):
    tool_input: dict
    tool_result: str




async def call_context7_mcp(state: COntext7State):

    client = MultiServerMCPClient(server_config)

    tools = await client.get_tools()

    resolve_tool = next(
        tool for tool in tools
        if tool.name == "resolve-library-id"
    )

    query_tool = next(
        tool for tool in tools
        if tool.name == "query-docs"
    )

    # Step 1: resolve library
    library_result = await resolve_tool.ainvoke({
        "libraryName": state["tool_input"]["libraryName"],
        "query": state["tool_input"]["query"]
    })

    print("Library:", library_result)

    # Step 2: query docs
    docs_result = await query_tool.ainvoke({
        "libraryId": "/langchain-ai/langgraph",
        "query": state["tool_input"]["query"]
    })

    return {
        "tool_input": state["tool_input"],
        "tool_result": str(docs_result)
    }

graph = StateGraph(COntext7State)

graph.add_node("context7", call_context7_mcp)

graph.add_edge(START, "context7")
graph.add_edge("context7", END)

app = graph.compile()

async def main():
    result = await app.ainvoke({
        "tool_input": {
            "query": "How do I create conditional edges in LangGraph?",
            "libraryName": "LangGraph"
        },
        "tool_result": ""
    })

    print(result["tool_result"])


if __name__ == "__main__":
    asyncio.run(main())