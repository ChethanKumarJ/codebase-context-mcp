"""MCP server for codebase context - v1 skeleton."""
import argparse
import asyncio
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server

# TODO: move indexer to separate module, this file is getting messy
server = Server("codebase-context")

# super simple in-memory index for now
# will replace with proper graph later
_index = {}

@server.tool()
async def search_code(query: str) -> str:
    """Fuzzy search over indexed files."""
    # naive substring search for v1 - works surprisingly ok
    results = []
    q = query.lower()
    for path, content in _index.items():
        if q in content.lower() or q in path.lower():
            # just return first 500 chars, hacky but fine for now
            results.append(f"{path}:\n{content[:500]}")
            if len(results) >= 5:
                break
    return "\n---\n".join(results) if results else "no matches"

@server.tool()
async def get_file_context(path: str) -> str:
    """Get file content."""
    # TODO: add imports/dependents
    return _index.get(path, "not indexed")

def build_index(root: Path):
    print(f"indexing {root}...")
    count = 0
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        # skip junk - this list will grow, I know
        if any(x in str(p) for x in [".git/", "node_modules/", "__pycache__", ".venv"]):
            continue
        try:
            if p.stat().st_size > 1_000_000:
                continue
            text = p.read_text(errors="ignore")
            # store relative path
            rel = str(p.relative_to(root))
            _index[rel] = text
            count += 1
        except Exception as e:
            # skip binary/unreadable, whatever
            continue
    print(f"indexed {count} files")

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, help="repo root to index")
    args = parser.parse_args()

    build_index(Path(args.root))

    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
