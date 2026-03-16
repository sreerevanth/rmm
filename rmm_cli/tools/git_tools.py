"""Git operations."""
from pathlib import Path
from typing import Optional
from rmm_cli.tools.command_tools import run_command

def git_init(directory: str = ".") -> dict:
    out, err, rc = run_command("git init", cwd=directory)
    return {"success": rc == 0, "output": out, "error": err}

def git_add(all: bool = True, files: list = None, directory: str = ".") -> dict:
    cmd = "git add -A" if all else f"git add {' '.join(files or [])}"
    out, err, rc = run_command(cmd, cwd=directory)
    return {"success": rc == 0, "output": out, "error": err}

def git_commit(message: str, directory: str = ".") -> dict:
    run_command('git config user.email "rmm@local"', cwd=directory)
    run_command('git config user.name "RMM"', cwd=directory)
    out, err, rc = run_command(f'git commit -m "{message}"', cwd=directory)
    return {"success": rc == 0, "output": out, "error": err}

def git_push(remote: str = "origin", branch: str = "main", directory: str = ".") -> dict:
    out, err, rc = run_command(f"git push {remote} {branch}", cwd=directory)
    return {"success": rc == 0, "output": out, "error": err}

def git_status(directory: str = ".") -> str:
    out, _, _ = run_command("git status --short", cwd=directory)
    return out

def git_log(n: int = 10, directory: str = ".") -> list:
    out, _, _ = run_command(f"git log --oneline -n {n}", cwd=directory)
    return [l.strip() for l in out.split("\n") if l.strip()] if out else []

def git_clone(url: str, destination: str = ".") -> dict:
    out, err, rc = run_command(f"git clone {url} {destination}")
    return {"success": rc == 0, "output": out, "error": err}

def is_git_repo(directory: str = ".") -> bool:
    _, _, rc = run_command("git rev-parse --is-inside-work-tree", cwd=directory)
    return rc == 0

def git_add_commit_push(message: str, directory: str = ".") -> dict:
    git_add(directory=directory)
    c = git_commit(message, directory=directory)
    if not c["success"]:
        return c
    return git_push(directory=directory)
