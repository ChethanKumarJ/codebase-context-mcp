# codebase-context-mcp

MCP server that gives coding agents actual context about your repo.

I kept running into the same problem with Claude Code / Cursor - they'd lose track of how files connect, especially in bigger repos. So I built this to index a codebase into a small graph and expose it over MCP.

Still early, works for Python/JS/TS repos for now.

## Quick start

```bash
pip install -e .
python -m src.server --root /path/to/your/repo
```

Then add to your Claude config (see `examples/claude_config.json`).

## What it does

- `search_code` - fuzzy search over indexed files
- `get_file_context` - get file + its imports/dependents

That's it for now. More tools coming.

## Limitations

- Only indexes text files under 1MB (skips binaries, node_modules, .git)
- Re-indexes on startup, no watching yet
