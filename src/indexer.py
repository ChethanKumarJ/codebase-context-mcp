"""Codebase indexer - walks repo and builds simple lookup."""
from pathlib import Path

# extensions we care about for now, will add more as needed
TEXT_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".md", ".json", ".txt", ".yml", ".yaml"}

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}

def should_index(path: Path, root: Path) -> bool:
    # skip hidden dirs except ones we explicitly want? keeping it simple
    try:
        rel_parts = path.relative_to(root).parts
    except ValueError:
        return False
    if any(part in SKIP_DIRS for part in rel_parts):
        return False
    if path.suffix.lower() not in TEXT_EXTS:
        # also allow files with no extension like Dockerfile, Makefile
        if path.name not in {"Dockerfile", "Makefile"} and path.suffix != "":
            return False
    return True

def build_index(root: Path) -> dict[str, str]:
    index = {}
    count = 0
    skipped_large = 0
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if not should_index(p, root):
            continue
        try:
            # 1MB limit - ran into memory issues with a 50MB log file lol
            if p.stat().st_size > 1_000_000:
                skipped_large += 1
                continue
            text = p.read_text(errors="ignore")
            rel = str(p.relative_to(root))
            index[rel] = text
            count += 1
        except Exception:
            # permission errors, broken symlinks, whatever - just skip
            continue
    print(f"indexed {count} files (skipped {skipped_large} large files)")
    return index

def extract_imports(content: str) -> list[str]:
    """super naive import extraction, works for py/js only."""
    imports = []
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("import ") or line.startswith("from "):
            imports.append(line)
        elif line.startswith("require(") or "from '" in line or 'from "' in line:
            imports.append(line)
    return imports[:20]  # cap it, don't need everything
