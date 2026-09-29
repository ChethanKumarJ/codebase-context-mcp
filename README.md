# codebase-context-mcp

MCP server that gives coding agents actual context about your repo.

I kept running into the same problem with Claude Code / Cursor - they'd lose track of how files connect, especially in bigger repos. So I built this to index a codebase into a small graph and expose it over MCP.

Still early, works for Python/JS/TS repos for now.

## Quick start

```bash
pip install -e .
python -m src.server --root /path/to/your/repo
```

Then add to your Claude config (see `examples/claude_config.json` - update the `cwd` and `--root` paths).

Restart Claude Code and you should see `search_code` and `get_file_context` tools.

## What it does

- `search_code(query)` - fuzzy search over indexed files. Tries path match first, then content. Returns up to 5 hits.
- `get_file_context(path)` - get file content + its imports (naive parsing for now). Capped at 4000 chars so we don't blow up context.

## How it works

Pretty simple:
1. On startup, walks `--root` and builds an in-memory dict of `relative_path -> content`
2. Skips `.git`, `node_modules`, `__pycache__`, `.venv`, binaries, files >1MB
3. Exposes the two tools above over stdio

No DB, no embeddings yet - just substring search. Honestly works fine for most repos under ~5k files.

## Running tests

```bash
pip install -e ".[dev]"
pytest -q
```

## Limitations / TODO

- Only indexes text files with known extensions (see `src/indexer.py:TEXT_EXTS`). Need to add more.
- Re-indexes on startup, no file watching yet. For now just restart the server.
- Import extraction is super naive - doesn't handle re-exports, dynamic imports, etc.
- No embeddings / semantic search. Might add later with a local model, but trying to keep it dependency-free for now.

If you hit a repo where it misses files, check `should_index()` - probably the extension filter.

## Why not just use X?

Tried a few existing MCP code servers, they were either too heavy (needed a DB, embeddings) or too dumb (just `cat` a file). Wanted something in the middle that starts instantly.

---

Built over a weekend, PRs welcome.
