import asyncio

from urllib.parse import parse_qs, urlparse

import httpx

from pydantic import AnyUrl

from mcp import ClientSession

from mcp.client.auth import (
    OAuthClientProvider,
    TokenStorage,
)

from mcp.client.streamable_http import streamable_http_client

from mcp.shared.auth import (
    OAuthClientInformationFull,
    OAuthClientMetadata,
    OAuthToken,
)


REMOTE_MCP_URL = (
    "https://example-server.modelcontextprotocol.io/mcp"
)


class InMemoryTokenStorage(TokenStorage):
    """
    Simple token storage for learning.

    Tokens disappear when the program stops.
    """

    def __init__(self):
        self.tokens = None
        self.client_info = None

    async def get_tokens(self) -> OAuthToken | None:
        return self.tokens

    async def set_tokens(self, tokens: OAuthToken) -> None:
        self.tokens = tokens

    async def get_client_info(
        self,
    ) -> OAuthClientInformationFull | None:
        return self.client_info

    async def set_client_info(
        self,
        client_info: OAuthClientInformationFull,
    ) -> None:
        self.client_info = client_info


async def handle_redirect(auth_url: str) -> None:
    """
    Called when OAuth needs the user to authorize the application.
    """

    print("\n" + "=" * 70)
    print("AUTHORIZATION REQUIRED")
    print("=" * 70)

    print("\nOpen this URL in your browser:\n")
    print(auth_url)

    print("\n" + "=" * 70)


async def handle_callback() -> tuple[str, str | None]:
    """
    Get the authorization callback URL from the user.
    """

    callback_url = input(
        "\nPaste the FULL callback URL here: "
    )

    parsed = urlparse(callback_url)

    params = parse_qs(parsed.query)

    code = params["code"][0]
    state = params.get("state", [None])[0]

    return (code, state)


async def main():

    print("Starting OAuth MCP client...\n")

    oauth_provider = OAuthClientProvider(

        server_url=REMOTE_MCP_URL,

        client_metadata=OAuthClientMetadata(

            client_name="MCP Tutorial Client",

            redirect_uris=[
                AnyUrl(
                    "http://localhost:3000/callback"
                )
            ],

            grant_types=[
                "authorization_code",
                "refresh_token",
            ],

            response_types=[
                "code"
            ],
            
            token_endpoint_auth_method="none",
        ),

        storage=InMemoryTokenStorage(),

        redirect_handler=handle_redirect,

        callback_handler=handle_callback,
    )

    print("OAuth provider created.")

    async with httpx.AsyncClient(
        auth=oauth_provider,
        follow_redirects=True,
    ) as http_client:

        print("HTTP client created.")

        async with streamable_http_client(
            REMOTE_MCP_URL,
            http_client=http_client,
        ) as (
            read_stream,
            write_stream,
            _,
        ):

            print("Connected to Streamable HTTP transport.")

            async with ClientSession(
                read_stream,
                write_stream,
            ) as session:

                print("Initializing MCP session...")

                await session.initialize()

                print("\nMCP connection established!")

                print("\nDiscovering tools...")

                result = await session.list_tools()

                print("\nAvailable tools:")

                for tool in result.tools:

                    print("-" * 60)

                    print("Name:", tool.name)

                    print(
                        "Description:",
                        tool.description,
                    )

                    print(
                        "Input schema:",
                        tool.inputSchema,
                    )


if __name__ == "__main__":
    asyncio.run(main())