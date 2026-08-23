from typing import TypedDict
import re

from langgraph.graph import StateGraph, START, END


# ============================================================
# 1. LangGraph State
# ============================================================

class Context7State(TypedDict):

    query: str
    library_name: str
    library_id: str
    result: str


# ============================================================
# 2. Parse Context7 resolve-library-id response
# ============================================================

def extract_library_id(result) -> str:
    """
    Extract a Context7-compatible library ID
    from the MCP resolve-library-id response.
    """

    # Context7 returns a list of MCP content blocks
    if not isinstance(result, list):
        raise TypeError(
            f"Expected list, got {type(result).__name__}"
        )

    text_parts = []

    for item in result:

        if (
            isinstance(item, dict)
            and item.get("type") == "text"
            and "text" in item
        ):
            text_parts.append(item["text"])

    if not text_parts:
        raise ValueError(
            "No text content found in Context7 response"
        )

    text = "\n".join(text_parts)

    # --------------------------------------------------------
    # Prefer the canonical LangGraph library
    # --------------------------------------------------------

    preferred_id = "/langchain-ai/langgraph"

    if preferred_id in text:
        return preferred_id

    # --------------------------------------------------------
    # Generic fallback
    # --------------------------------------------------------

    matches = re.findall(
        r"Context7-compatible library ID:\s*(/\S+)",
        text
    )

    if not matches:
        raise ValueError(
            "No Context7-compatible library ID found"
        )

    return matches[0]


# ============================================================
# 3. Format documentation response
# ============================================================

def format_docs(result) -> str:
    """
    Convert Context7 query-docs response
    into a readable, cleaner string.
    """

    if result is None:
        return "No documentation available."

    # If MCP directly returned a string
    if isinstance(result, str):
        text = result.strip()
        return text if text else "No documentation available."

    # If MCP returned content blocks
    if isinstance(result, list):

        text_parts = []

        for item in result:

            if (
                isinstance(item, dict)
                and item.get("type") == "text"
                and "text" in item
            ):
                text_parts.append(item["text"])

        if text_parts:
            text = "\n\n".join(text_parts).strip()
            return text if text else "No documentation available."

    # Last-resort fallback
    text = str(result).strip()
    return text if text else "No documentation available."


# ============================================================
# 4. Build LangGraph
# ============================================================

def build_graph(context7):

    # --------------------------------------------------------
    # Node 1: Resolve library
    # --------------------------------------------------------

    async def resolve_node(
        state: Context7State
    ):

        print("\n🔎 Resolving library...")

        raw_result = await context7.resolve_library(
            library_name=state["library_name"],
            query=state["query"]
        )

        library_id = extract_library_id(
            raw_result
        )

        print(
            f"✅ Library resolved: {library_id}"
        )

        return {
            "library_id": library_id
        }

    # --------------------------------------------------------
    # Node 2: Query documentation
    # --------------------------------------------------------

    async def docs_node(
        state: Context7State
    ):

        print(
            "📚 Querying documentation..."
        )

        raw_result = await context7.query_docs(
            library_id=state["library_id"],
            query=state["query"]
        )

        formatted_result = format_docs(
            raw_result
        )

        return {
            "result": formatted_result
        }

    # --------------------------------------------------------
    # Create graph
    # --------------------------------------------------------

    graph = StateGraph(
        Context7State
    )

    # Add nodes
    graph.add_node(
        "resolve_library",
        resolve_node
    )

    graph.add_node(
        "query_docs",
        docs_node
    )

    # Edges
    graph.add_edge(
        START,
        "resolve_library"
    )

    graph.add_edge(
        "resolve_library",
        "query_docs"
    )

    graph.add_edge(
        "query_docs",
        END
    )

    # Compile
    return graph.compile()