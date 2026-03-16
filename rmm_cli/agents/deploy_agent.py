"""Deploy Agent — handles application deployment."""
import json
from rmm_cli.tools.deploy_tools import generate_dockerfile, generate_docker_compose, write_deployment_files
from rmm_cli.tools.command_tools import run_command
from rmm_cli.logger import get_logger
logger = get_logger(__name__)

SYSTEM = """You are a DevOps expert. Suggest a deployment strategy.
Respond ONLY with valid JSON:
{"platform": "docker|vercel|heroku|local", "steps": [], "commands": []}"""

class DeployAgent:
    def __init__(self, router, config):
        self.router = router
        self.config = config

    async def deploy(self, results: dict, plan: dict) -> dict:
        tech = plan.get("technologies", [])
        prompt = f"Project: {plan.get('task_summary','')}\nTech: {', '.join(tech)}\nSuggest deployment."
        response = await self.router.complete(task="deploy", prompt=prompt, system=SYSTEM)
        strategy = self._parse(response)
        platform = strategy.get("platform", "docker")
        port = 8000 if any(t in tech for t in ["fastapi","flask","django"]) else 3000
        write_deployment_files(tech, port, plan.get("task_summary","app"))
        if platform == "docker":
            out, err, rc = run_command("docker build -t rmm-app . 2>&1")
            return {"success": rc == 0, "platform": "docker", "url": f"http://localhost:{port}", "error": err if rc != 0 else ""}
        return {"success": True, "platform": platform, "url": "see platform dashboard"}

    def _parse(self, response: str) -> dict:
        try:
            text = response.strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
        except Exception:
            pass
        return {"platform": "docker", "steps": [], "commands": []}
