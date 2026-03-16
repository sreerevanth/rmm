"""Package manager integrations."""
from pathlib import Path
from rmm_cli.tools.command_tools import run_command, get_pip

def install_dependencies(packages: list, manager: str = "pip", dev: bool = False) -> dict:
    if not packages:
        return {"success": True, "output": "nothing to install", "error": ""}
    if manager == "pip":
        pip = get_pip()
        out, err, rc = run_command(f"{pip} install {' '.join(packages)} -q")
        return {"success": rc == 0, "output": out, "error": err}
    if manager == "npm":
        flag = "--save-dev" if dev else "--save"
        out, err, rc = run_command(f"npm install {' '.join(packages)} {flag} --quiet")
        return {"success": rc == 0, "output": out, "error": err}
    if manager == "yarn":
        flag = "--dev" if dev else ""
        out, err, rc = run_command(f"yarn add {' '.join(packages)} {flag} --silent")
        return {"success": rc == 0, "output": out, "error": err}
    return {"success": False, "output": "", "error": f"Unknown manager: {manager}"}

def install_requirements_file(path: str = "requirements.txt") -> dict:
    if not Path(path).exists():
        return {"success": False, "output": "", "error": f"{path} not found"}
    pip = get_pip()
    out, err, rc = run_command(f"{pip} install -r {path} -q")
    return {"success": rc == 0, "output": out, "error": err}

def write_requirements_txt(packages: list, path: str = "requirements.txt") -> None:
    Path(path).write_text("\n".join(packages) + "\n", encoding="utf-8")
