"""Review Agent — validates output and provides feedback."""
import json
from rmm_cli.tools.file_tools import read_file
from rmm_cli.logger import get_logger
logger = get_logger(__name__)

SYSTEM = """You are a senior software engineer doing a code review.
Respond ONLY with valid JSON:
{
  "passed": true,
  "score": 85,
  "issues": ["issue 1"],
  "feedback": "concise feedback",
  "suggestions": ["improvement 1"]
}"""

class ReviewAgent:
    def __init__(self, router, config):
        self.router = router
        self.config = config

    async def review(self, results: dict, plan: dict, task: str) -> dict:
        written = results.get("files", {}).get("written", [])
        errors = results.get("terminal", {}).get("errors", [])
        previews = []
        for path in written[:4]:
            try:
                previews.append(f"--- {path} ---\n{read_file(path)[:600]}")
            except Exception:
                pass
        prompt = (
            f"Task: {task}\nFiles: {', '.join(written) or 'none'}\n"
            f"Terminal errors: {'; '.join(errors) or 'none'}\n\n"
            + "\n\n".join(previews)
        )
        response = await self.router.complete(task="review", prompt=prompt, system=SYSTEM)
        return self._parse(response, errors)

    def _parse(self, response: str, errors: list) -> dict:
        try:
            text = response.strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                result = json.loads(text[start:end])
                if errors and result.get("passed"):
                    result["passed"] = False
                    result["feedback"] = "; ".join(errors[:3])
                return result
        except Exception:
            pass
        passed = len(errors) == 0
        return {"passed": passed, "score": 70 if passed else 40,
                "issues": errors, "feedback": "; ".join(errors) if errors else "OK", "suggestions": []}
