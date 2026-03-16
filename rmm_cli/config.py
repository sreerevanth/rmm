"""RMM Configuration Manager"""
import os
from pathlib import Path
from typing import Any
import yaml
from dotenv import load_dotenv
from rich.table import Table
from rmm_cli.logger import get_logger

logger = get_logger(__name__)
ROOT = Path(__file__).parent.parent
ENV_FILE = ROOT / ".env"
MODELS_YAML = ROOT / "configs" / "models.yaml"

class Config:
    def __init__(self):
        self._api_keys = {}
        self._models = {}
        self.providers_loaded = False

    def load(self):
        load_dotenv(ENV_FILE)
        self._api_keys = {
            "gemini":       os.getenv("GEMINI_API_KEY", ""),
            "groq":         os.getenv("GROQ_API_KEY", ""),
            "deepseek":     os.getenv("DEEPSEEK_API_KEY", ""),
            "huggingface":  os.getenv("HUGGINGFACE_API_KEY", ""),
            "ollama_host":  os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        }
        if MODELS_YAML.exists():
            with open(MODELS_YAML) as f:
                self._models = yaml.safe_load(f) or {}
        else:
            self._models = self._defaults()
        available = [k for k, v in self._api_keys.items() if v and k != "ollama_host"]
        self.providers_loaded = len(available) >= 1

    def _defaults(self):
        return {
            "routing": {
                "frontend": {"provider": "gemini",      "model": "gemini-1.5-pro"},
                "backend":  {"provider": "deepseek",    "model": "deepseek-coder"},
                "fast":     {"provider": "groq",        "model": "llama3-70b-8192"},
                "debug":    {"provider": "huggingface", "model": "codellama/CodeLlama-34b-Instruct-hf"},
                "deploy":   {"provider": "groq",        "model": "llama3-70b-8192"},
                "fallback": {"provider": "ollama",      "model": "codellama"},
                "default":  {"provider": "groq",        "model": "llama3-70b-8192"},
            },
            "providers": {
                "gemini":      {"temperature": 0.7, "max_tokens": 8192},
                "groq":        {"temperature": 0.3, "max_tokens": 4096},
                "deepseek":    {"temperature": 0.2, "max_tokens": 8192},
                "huggingface": {"temperature": 0.3, "max_tokens": 4096},
                "ollama":      {"temperature": 0.5, "num_predict": 4096},
            },
        }

    def get(self, key, default=None):
        return self._models.get("system", {}).get(key, default)

    def get_api_key(self, provider: str) -> str:
        return self._api_keys.get(provider, "")

    def get_model_config(self, task_type: str) -> dict:
        r = self._models.get("routing", {})
        return r.get(task_type, r.get("default", {"provider": "ollama", "model": "codellama"}))

    def get_provider_config(self, provider: str) -> dict:
        return self._models.get("providers", {}).get(provider, {})

    def get_ollama_host(self) -> str:
        return self._api_keys.get("ollama_host", "http://localhost:11434")

    def display(self) -> Table:
        t = Table(title="RMM Configuration", show_header=True)
        t.add_column("Key", style="cyan")
        t.add_column("Value", style="white")
        for k, v in self._api_keys.items():
            if k == "ollama_host":
                t.add_row(k, v)
            else:
                masked = ("*" * 8 + v[-4:]) if len(v) > 4 else ("[dim]not set[/dim]")
                t.add_row(k, masked)
        return t
