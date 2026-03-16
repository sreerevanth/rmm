"""Shell command execution."""
import subprocess
import os
import shutil
from typing import Optional

def run_command(command: str, cwd: Optional[str] = None, timeout: int = 120, env: Optional[dict] = None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    try:
        r = subprocess.run(command, shell=True, cwd=cwd, capture_output=True,
                           text=True, timeout=timeout, env=merged)
        return r.stdout.strip(), r.stderr.strip(), r.returncode
    except subprocess.TimeoutExpired:
        return "", f"Timed out after {timeout}s", 1
    except Exception as e:
        return "", str(e), 1

def run_commands_sequential(commands: list, cwd: Optional[str] = None, stop_on_error: bool = False):
    results = []
    for cmd in commands:
        out, err, rc = run_command(cmd, cwd=cwd)
        results.append({"command": cmd, "stdout": out, "stderr": err, "returncode": rc})
        if stop_on_error and rc != 0:
            break
    return results

def check_available(command: str) -> bool:
    return shutil.which(command) is not None

def get_python() -> str:
    for cmd in ["python3", "python"]:
        if check_available(cmd):
            return cmd
    return "python"

def get_pip() -> str:
    for cmd in ["pip3", "pip"]:
        if check_available(cmd):
            return cmd
    return "pip"
