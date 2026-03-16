"""Coder Agent — generates and writes code files."""
import json
from pathlib import Path
from rmm_cli.tools.file_tools import write_file, read_file
from rmm_cli.logger import get_logger
logger = get_logger(__name__)

SYSTEM = """You are an expert software engineer.
Generate complete, production-quality code.
Respond ONLY with valid JSON — no markdown fences:
{
  "files": [{"path": "relative/path.py", "content": "full content", "description": "what it does"}],
  "summary": "what was generated"
}
Write complete working code. No placeholders."""

class CoderAgent:
    def __init__(self, router, config):
        self.router = router
        self.config = config

    async def generate(self, plan: dict, task: str) -> dict:
        if not plan.get("files_to_create"):
            return {"files": [], "written": [], "summary": "No files to generate"}
        prompt = (
            f"Task: {task}\n"
            f"Technologies: {', '.join(plan.get('technologies', []))}\n"
            f"Files to create:\n" + "\n".join(f"  - {f}" for f in plan["files_to_create"]) + "\n"
            f"Steps:\n" + "\n".join(f"  {i+1}. {s}" for i, s in enumerate(plan.get("steps", [])))
        )
        response = await self.router.complete(task=task, prompt=prompt, system=SYSTEM)
        result = self._parse(response)
        written = []
        for fi in result.get("files", []):
            if fi.get("path") and fi.get("content"):
                try:
                    write_file(fi["path"], fi["content"])
                    written.append(fi["path"])
                except Exception as e:
                    logger.error(f"Write failed {fi['path']}: {e}")
        result["written"] = written
        return result

    async def fix(self, path: str, error: str, task: str) -> dict:
        try:
            original = read_file(path)
        except Exception:
            original = ""
        prompt = f"Fix this file.\nFile: {path}\nError: {error}\nOriginal:\n{original}"
        response = await self.router.complete(task=f"fix {path}", prompt=prompt, system=SYSTEM)
        result = self._parse(response)
        for fi in result.get("files", []):
            if fi.get("path") and fi.get("content"):
                write_file(fi["path"], fi["content"])
        return result

    def _parse(self, response: str) -> dict:
        try:
            text = response.strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
        except Exception:
            pass
        return {"files": [], "summary": response[:500]}
