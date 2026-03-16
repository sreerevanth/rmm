"""RMM Shared Utilities"""
import re
import os
from pathlib import Path
from typing import Optional


def slugify(text: str) -> str:
    """Convert text to a filesystem-safe slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:40]


def truncate(text: str, max_len: int = 100, suffix: str = "...") -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len - len(suffix)] + suffix


def extract_code_blocks(text: str) -> list[dict]:
    """Extract fenced code blocks from markdown text."""
    pattern = r"```(\w+)?\n([\s\S]*?)```"
    matches = re.findall(pattern, text)
    return [{"language": lang or "text", "code": code.strip()} for lang, code in matches]


def detect_language(filename: str) -> str:
    """Detect programming language from filename extension."""
    ext_map = {
        ".py": "python", ".js": "javascript", ".ts": "typescript",
        ".jsx": "jsx", ".tsx": "tsx", ".html": "html", ".css": "css",
        ".json": "json", ".yaml": "yaml", ".yml": "yaml",
        ".sh": "bash", ".bat": "batch", ".md": "markdown",
        ".sql": "sql", ".go": "go", ".rs": "rust", ".java": "java",
    }
    ext = Path(filename).suffix.lower()
    return ext_map.get(ext, "text")


def find_project_root(start: str = ".") -> Optional[str]:
    """Walk up directory tree to find a project root marker."""
    markers = ["package.json", "requirements.txt", "pyproject.toml",
               "setup.py", ".git", "Makefile", "Cargo.toml"]
    current = Path(start).resolve()
    for _ in range(8):
        for marker in markers:
            if (current / marker).exists():
                return str(current)
        parent = current.parent
        if parent == current:
            break
        current = parent
    return str(Path(start).resolve())


def count_tokens_approx(text: str) -> int:
    """Rough token count estimate (1 token ≈ 4 chars)."""
    return len(text) // 4


def format_file_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes //= 1024
    return f"{size_bytes} GB"


def is_binary_file(path: str) -> bool:
    """Check if a file is binary (not text)."""
    try:
        with open(path, "rb") as f:
            chunk = f.read(1024)
        return b"\x00" in chunk
    except Exception:
        return True


def safe_json_loads(text: str, default=None):
    """Try to parse JSON, return default on failure."""
    import json
    try:
        # Strip markdown fences if present
        clean = text.strip()
        start = clean.find("{")
        end = clean.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(clean[start:end])
        return json.loads(clean)
    except Exception:
        return default
