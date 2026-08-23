import os 
from dotenv import load_dotenv
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

token = os.getenv("GITHUB_TOKEN")

headers = {
    "Authorization": f"Bearer {token}"
}

server_config = {
    "github_mcp_cloud": {
        "url": "https://api.githubcopilot.com/mcp/",
        "transport": "http",  # Must be "http" for GitHub Copilot MCP (Streamable HTTP)
        "headers": headers
    }
}

async def main():
    print("🔌 Connecting to Remote MCP Server...")
    
    # Initialize the client without a context manager
    client = MultiServerMCPClient(server_config)
    
    # Get the tools (must be awaited)
    tools = await client.get_tools()
    
    print(f"✅ Connected! Found {len(tools)} tools:")
    for tool in tools:
        print(f"- {tool.name}")

if __name__ == "__main__":
    asyncio.run(main())