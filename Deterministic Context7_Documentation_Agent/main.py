import asyncio

from config import server_config as SERVER_CONFIG
from context7_services import Context7Services as Context7Service
from graph import build_graph


def print_structured_result(library_name: str, query: str, result: str):
    text = (result or "No documentation available.").strip()

    print("\n" + "=" * 80)
    print(f"{library_name.upper()} DOCUMENTATION")
    print("=" * 80)
    print(f"Library: {library_name}")
    print(f"Query: {query}")
    print("-" * 80)
    print(text)
    print("=" * 80)


async def main():

    #context7 = Context7Service(SERVER_CONFIG)

    try:
        async with Context7Service(SERVER_CONFIG) as context7:
            # --------------------------------
            # 1. Open MCP session and build graph
            # --------------------------------
            app = build_graph(context7)

            # --------------------------------
            # 2. Run loop until exit
            # --------------------------------
            while True:
                print("\n" + "=" * 60)

                try:
                    library_name = input(
                        "Library name (or 'exit' to quit): "
                    ).strip()
                except EOFError:
                    print("\nNo more input. Closing cleanly.")
                    break
                except KeyboardInterrupt:
                    print("\nInterrupted. Closing cleanly.")
                    break

                if library_name.lower() == "exit":
                    print("\nClosing Context7 connection gracefully.")
                    break

                if not library_name:
                    print("Please enter a library name.")
                    continue

                try:
                    query = input(
                        f"Ask about {library_name}: "
                    ).strip()
                except EOFError:
                    print("\nNo more input. Closing cleanly.")
                    break
                except KeyboardInterrupt:
                    print("\nInterrupted. Closing cleanly.")
                    break

                if query.lower() == "exit":
                    print("\nClosing Context7 connection gracefully.")
                    break

                if not query:
                    print("Please enter a question for the selected library.")
                    continue

                result = await app.ainvoke({
                    "query": query,
                    "library_name": library_name,
                    "library_id": "",
                    "result": ""
                })

                print_structured_result(
                    library_name=library_name,
                    query=query,
                    result=result.get("result", "")
                )

    except Exception as exc:
        print(f"\nUnexpected error: {exc}")
        raise


if __name__ == "__main__":
    asyncio.run(main())