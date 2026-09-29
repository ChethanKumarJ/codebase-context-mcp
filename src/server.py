"""MCP server for codebase context."""
import argparse
import asyncio
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server

from .indexer import build_index, extract_imports

server = Server("codebase-context")

_index: dict[str, str] = {}

@server.tool()
async def search_code(query: str) -> str:
    """Fuzzy search over indexed files."""
    results = []
    q = query.lower()
    for path, content in _index.items():
        # check path first, it's cheaper
        if q in path.lower():
            results.append(f"{path}:\n{content[:800]}")
        elif q in content.lower():
            # only show snippet around match? for now just head
            results.append(f"{path}:\n{content[:800]}")
        if len(results) >= 5:
            break
    return "\n---\n".join(results) if results else "no matches found"

@server.tool()
async def get_file_context(path: str) -> str:
    """Get file content + its imports."""
    content = _index.get(path)
    if not content:
        return f"not indexed: {path}"
    imports = extract_imports(content)
    header = f"# {path}\n"
    if imports:
        header += "imports:\n" + "\n".join(f"  - {imp}" for imp in imports) + "\n\n"
    # cap at 4000 chars so we don't blow up context
    return header + content[:4000]

async def main():
    parser = argparse.ArgumentParser(description="MCP server for codebase context")
    parser.add_argument("--root", required=True, help="repo root to index")
    args = parser.parse_args()

    global _index
    _index = build_index(Path(args.root))

    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
