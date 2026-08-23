from fastmcp import FastMCP

mcp = FastMCP("Custom Weather Server")

@mcp.tool()
def get_weather(location: str) -> str:
    """Get the current weather for a location."""
    return f"The weather in {location} is 72°F and beautifully sunny! ☀️"

if __name__ == "__main__":
    print("Starting custom remote server on http://localhost:8000/sse")
    # By running on SSE transport, this acts exactly like a remote server
    # that any client could connect to over the internet.
    mcp.run(transport="sse", port=8000)
