import os
from dotenv import load_dotenv
load_dotenv()

context_token = os.getenv('CONTEXT_7_MCP')

if not context_token:
    raise RuntimeError("CONTEXT_7_MCP token not found in environment variables. Please set it in your .env file.")


server_config = {
    "context7":{
        "url": "https://mcp.context7.com/mcp",
        "transport": "http",
        "headers": {
            "Authorization": f"Bearer {context_token}"
        }
    }
}

