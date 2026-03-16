"""File system operations."""
import shutil
from pathlib import Path
from typing import Optional

def write_file(path: str, content: str, overwrite: bool = True) -> bool:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and not overwrite:
        return False
    p.write_text(content, encoding="utf-8")
    return True

def read_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")

def append_file(path: str, content: str) -> bool:
    with open(path, "a", encoding="utf-8") as f:
        f.write(content)
    return True

def delete_file(path: str) -> bool:
    p = Path(path)
    if p.exists():
        p.unlink()
        return True
    return False

def create_directory(path: str) -> bool:
    Path(path).mkdir(parents=True, exist_ok=True)
    return True

def list_files(directory: str = ".", recursive: bool = True, extensions: Optional[list] = None) -> list:
    base = Path(directory)
    if not base.exists():
        return []
    files = list(base.rglob("*")) if recursive else list(base.iterdir())
    result = [str(f) for f in files if f.is_file() and (not extensions or f.suffix in extensions)]
    return sorted(result)

def file_exists(path: str) -> bool:
    return Path(path).exists()

def replace_in_file(path: str, old: str, new: str) -> bool:
    content = read_file(path)
    if old not in content:
        return False
    write_file(path, content.replace(old, new))
    return True
