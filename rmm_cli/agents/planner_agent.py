"""Planner Agent — turns user requests into structured execution plans."""
import json
from rmm_cli.logger import get_logger
logger = get_logger(__name__)

SYSTEM = """You are an expert software engineering planner.
Given a user task, produce a structured execution plan.
Respond ONLY with valid JSON — no explanation, no markdown fences:
{
  "task_summary": "brief description",
  "task_type": "frontend|backend|fullstack|debug|deploy|test|other",
  "steps": ["step 1", "step 2"],
  "files_to_create": ["path/file.py"],
  "commands_to_run": ["pip install ..."],
  "technologies": ["python", "fastapi"],
  "needs_deployment": false
}"""

REPLAN_SYSTEM = """You are fixing a failed software engineering plan.
Given the original task and review feedback produce a corrected plan.
Respond ONLY with valid JSON in the same format."""

class PlannerAgent:
    def __init__(self, router, config):
        self.router = router
        self.config = config

    async def plan(self, task: str) -> dict:
        response = await self.router.complete(task=task, prompt=f"Plan this task:\n\n{task}", system=SYSTEM)
        return self._parse(response, task)

    async def replan(self, task: str, feedback: str) -> dict:
        prompt = f"Original task:\n{task}\n\nFeedback:\n{feedback}\n\nProduce corrected plan."
        response = await self.router.complete(task=task, prompt=prompt, system=REPLAN_SYSTEM)
        return self._parse(response, task)

    def _parse(self, response: str, task: str) -> dict:
        try:
            text = response.strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                text = text[start:end]
            return json.loads(text)
        except Exception as e:
            logger.warning(f"Plan parse failed: {e}")
            return {"task_summary": task[:100], "task_type": "other", "steps": ["Execute task"],
                    "files_to_create": [], "commands_to_run": [], "technologies": [], "needs_deployment": False}
