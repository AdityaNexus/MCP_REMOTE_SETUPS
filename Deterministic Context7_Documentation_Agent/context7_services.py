from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools


class Context7Services:
    def __init__(self, server_config):
        self.server_config = server_config

        self.client = MultiServerMCPClient(server_config)

        self.session = None
        self.session_context = None
        self.resolve_tool = None
        self.query_tool = None

    async def __aenter__(self):
        """Start one presistence MCP session 
        and load the contex7 tools"""
        self.session_context = self.client.session(
            "context7"
        )
        self.session = await self.session_context.__aenter__()
        tools = await load_mcp_tools(self.session)

        self.resolve_tool = self._find_tool(
            tools,
            "resolve-library-id"
        )

        self.query_tool = self._find_tool(
            tools,
            "query-docs"
        )

        print("✅ Context7 MCP session started")
        print("✅ Context7 tools loaded")
        return self

    async def __aexit__(self,exc_type, exc_value, traceback):
        """Close the persistent MCP session gracefully."""
        if self.session_context is not None:
            try:
                await self.session_context.__aexit__(
                    exc_type, exc_value, traceback
                )
            finally:
                self.session_context = None
                self.session = None
                self.resolve_tool = None
                self.query_tool = None

            print("🛑 Context7 MCP session closed")

    def _find_tool(self, tools, name):
        """
        Find a particular MCP tool.
        """

        for tool in tools:
            if tool.name == name:
                return tool

        raise RuntimeError(
            f"MCP tool '{name}' not found"
        )

    async def resolve_library(
        self,
        library_name: str,
        query: str
    ):
        """
        Resolve a human library name
        into a Context7 library ID.
        """

        return await self.resolve_tool.ainvoke({
            "libraryName": library_name,
            "query": query
        })

    async def query_docs(
        self,
        library_id: str,
        query: str
    ):
        """
        Query documentation from Context7.
        """

        return await self.query_tool.ainvoke({
            "libraryId": library_id,
            "query": query
        })
