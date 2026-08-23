import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

REMOTE_MCP_URL = "https://example-server.modelcontextprotocol.io/mcp"

async def main():
    print("Connecting to remote MCP server>>>>>")

    async with streamable_http_client(REMOTE_MCP_URL) as (
        read_stream,
        write_stream,
        _,
    ):
        async with ClientSession(
            read_stream=read_stream,
            write_stream=write_stream,

        ) as session:
           print("Initializing MCP session...")
           await session.initialize()
           print("Connected!\n")

           print("Discovering tools...\n")

           result = await session.list_tools()

           for tool in result.tools:
              print(f"Tool: {tool.name}")
              print(f"Description: {tool.description}")
              print(f"Input schema: {tool.inputSchema}")
              print("-" * 60)
 

if __name__ == "__main__":
    asyncio.run(main())