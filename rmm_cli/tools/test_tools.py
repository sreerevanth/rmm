"""Test generation and execution."""
from pathlib import Path
from rmm_cli.tools.command_tools import run_command, get_python

def run_pytest(directory: str = ".") -> dict:
    python = get_python()
    out, err, rc = run_command(f"{python} -m pytest -v --tb=short", cwd=directory, timeout=180)
    return {"success": rc == 0, "output": out, "error": err}

def run_specific_test(test_file: str) -> dict:
    python = get_python()
    out, err, rc = run_command(f"{python} -m pytest -v {test_file} --tb=short", timeout=120)
    return {"success": rc == 0, "output": out, "error": err}

def discover_test_files(directory: str = ".") -> list:
    base = Path(directory)
    files = list(base.rglob("test_*.py")) + list(base.rglob("*_test.py"))
    return [str(f) for f in files]

def generate_test_template(module_path: str, functions: list) -> str:
    stem = Path(module_path).stem
    lines = ['"""Auto-generated tests by RMM."""', "", "import pytest", f"# from {stem} import *", ""]
    for fn in functions:
        lines += [f"def test_{fn}():", f'    """Test {fn}."""', "    pass", ""]
    return "\n".join(lines)

def parse_pytest_output(output: str) -> dict:
    passed = failed = 0
    for line in output.split("\n"):
        ll = line.lower()
        if " passed" in ll:
            try: passed = int(ll.split(" passed")[0].split()[-1])
            except ValueError: pass
        if " failed" in ll:
            try: failed = int(ll.split(" failed")[0].split()[-1])
            except ValueError: pass
    return {"passed": passed, "failed": failed, "success": failed == 0}
