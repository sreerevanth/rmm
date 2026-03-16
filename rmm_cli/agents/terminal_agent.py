"""Terminal Agent — runs shell commands safely."""
from rmm_cli.tools.command_tools import run_command
from rmm_cli.tools.dependency_tools import install_dependencies
from rmm_cli.logger import get_logger
logger = get_logger(__name__)

BLOCKED = ["rm -rf /", "mkfs", "dd if=", ":(){:|:&};:", "sudo rm -rf", "format c:"]

TECH_DEPS = {
    "fastapi": ("pip", ["fastapi", "uvicorn"]),
    "flask":   ("pip", ["flask"]),
    "django":  ("pip", ["django"]),
    "pydantic":("pip", ["pydantic"]),
    "sqlalchemy": ("pip", ["sqlalchemy"]),
    "react":   ("npm", ["react", "react-dom"]),
    "next":    ("npm", ["next", "react", "react-dom"]),
    "express": ("npm", ["express"]),
    "vue":     ("npm", ["vue"]),
}

class TerminalAgent:
    def __init__(self, router, config):
        self.router = router
        self.config = config

    async def execute(self, plan: dict, task: str) -> dict:
        results = {"commands_run": [], "outputs": [], "errors": []}

        for tech in plan.get("technologies", []):
            info = TECH_DEPS.get(tech.lower())
            if info:
                manager, pkgs = info
                res = install_dependencies(pkgs, manager)
                results["commands_run"].append(f"{manager} install {' '.join(pkgs)}")
                if not res["success"]:
                    results["errors"].append(res["error"])

        for cmd in plan.get("commands_to_run", []):
            if not self._safe(cmd):
                results["errors"].append(f"Blocked: {cmd}")
                continue
            out, err, rc = run_command(cmd)
            results["commands_run"].append(cmd)
            results["outputs"].append(out)
            if rc != 0:
                results["errors"].append(f"{cmd}: {err}")

        return results

    async def run(self, command: str):
        if not self._safe(command):
            return "", f"Blocked: {command}", 1
        return run_command(command)

    def _safe(self, cmd):
        c = cmd.lower()
        return not any(b in c for b in BLOCKED)
