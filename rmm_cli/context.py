"""
RMM Context Manager
Tracks conversation history, task results, and session state.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from pathlib import Path
import json

HISTORY_FILE = Path(__file__).parent.parent / "logs" / "history.json"


@dataclass
class TaskRecord:
    timestamp: str
    task: str
    task_type: str
    provider: str
    model: str
    files_written: list
    success: bool
    review_score: int = 0


class ContextManager:
    """Maintains session state and persists task history."""

    def __init__(self):
        self.session_tasks: list[TaskRecord] = []
        self.current_project_dir: str = "."
        self.conversation: list[dict] = []
        self._load_history()

    def add_task(self, task: str, task_type: str, provider: str, model: str,
                 files_written: list, success: bool, review_score: int = 0):
        record = TaskRecord(
            timestamp=datetime.now().isoformat(),
            task=task,
            task_type=task_type,
            provider=provider,
            model=model,
            files_written=files_written,
            success=success,
            review_score=review_score,
        )
        self.session_tasks.append(record)
        self._save_history()

    def add_message(self, role: str, content: str):
        self.conversation.append({"role": role, "content": content})
        # Keep last 20 messages to avoid bloat
        if len(self.conversation) > 20:
            self.conversation = self.conversation[-20:]

    def get_recent_tasks(self, n: int = 5) -> list[TaskRecord]:
        return self.session_tasks[-n:]

    def get_context_summary(self) -> str:
        """Return a brief summary of recent work for use in prompts."""
        if not self.session_tasks:
            return ""
        recent = self.get_recent_tasks(3)
        lines = ["Recent work in this session:"]
        for r in recent:
            status = "✔" if r.success else "✗"
            lines.append(f"  {status} {r.task[:60]} ({r.task_type})")
        return "\n".join(lines)

    def set_project_dir(self, path: str):
        self.current_project_dir = path

    def clear(self):
        self.conversation = []
        self.session_tasks = []

    def _save_history(self):
        try:
            HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
            data = [vars(r) for r in self.session_tasks[-50:]]
            HISTORY_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _load_history(self):
        try:
            if HISTORY_FILE.exists():
                data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
                self.session_tasks = [TaskRecord(**r) for r in data[-10:]]
        except Exception:
            pass
