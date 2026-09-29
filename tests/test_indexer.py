"""tests for indexer - run with pytest"""
from pathlib import Path
import tempfile
from src.indexer import build_index, should_index

def test_should_index_skips_git():
    root = Path("/tmp/fake")
    assert not should_index(Path("/tmp/fake/.git/config"), root)
    assert not should_index(Path("/tmp/fake/node_modules/foo.js"), root)

def test_build_index_basic():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "main.py").write_text("import os\nprint('hi')")
        (root / "README.md").write_text("# hello")
        # should skip this
        (root / ".git").mkdir()
        (root / ".git" / "config").write_text("git stuff")

        idx = build_index(root)
        # paths are relative
        assert "main.py" in idx
        assert "README.md" in idx
        assert ".git/config" not in idx

def test_build_index_skips_large():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        # create a file just over 1MB
        big = root / "big.txt"
        big.write_bytes(b"x" * (1_000_001))
        (root / "small.txt").write_text("hi")

        idx = build_index(root)
        assert "small.txt" in idx
        assert "big.txt" not in idx
