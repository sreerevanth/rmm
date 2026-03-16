"""RMM Model Router"""
import re
from typing import Optional
from rmm_cli.config import Config
from rmm_cli.logger import get_logger

logger = get_logger(__name__)

PATTERNS = [
    (r"\b(react|vue|svelte|angular|ui|frontend|html|css|tailwind|component|dashboard|landing|design)\b", "frontend"),
    (r"\b(api|backend|server|fastapi|flask|django|express|database|sql|postgres|mongo|endpoint|rest)\b",  "backend"),
    (r"\b(quick|fast|simple|explain|what|summarize|list|outline)\b",                                      "fast"),
    (r"\b(debug|fix|error|bug|issue|refactor|improve|optimize|review|audit)\b",                           "debug"),
    (r"\b(deploy|launch|publish|docker|kubernetes|aws|gcp|azure|heroku|vercel|netlify)\b",                "deploy"),
]

class ModelRouter:
    def __init__(self, config: Config):
        self.config = config
        self._cache = {}

    def route(self, task: str, force: Optional[str] = None) -> dict:
        task_type = force or self._classify(task)
        mc = self.config.get_model_config(task_type)
        provider, model = self._resolve(mc.get("provider","ollama"), mc.get("model","codellama"), task_type)
        pc = self.config.get_provider_config(provider)
        return {"provider": provider, "model": model, "task_type": task_type, **pc}

    def _classify(self, task: str) -> str:
        t = task.lower()
        for pattern, cat in PATTERNS:
            if re.search(pattern, t):
                return cat
        return "default"

    def _resolve(self, preferred: str, model: str, task_type: str):
        if preferred == "ollama":
            return preferred, model
        if self.config.get_api_key(preferred):
            return preferred, model
        for fb in ["groq", "gemini", "deepseek", "huggingface", "ollama"]:
            if fb == preferred:
                continue
            if fb == "ollama":
                fm = self.config.get_model_config("fallback").get("model", "codellama")
                logger.warning(f"No key for {preferred}, falling back to ollama/{fm}")
                return "ollama", fm
            if self.config.get_api_key(fb):
                fm = self.config.get_model_config(fb).get("model", model)
                logger.warning(f"No key for {preferred}, falling back to {fb}/{fm}")
                return fb, fm
        return "ollama", "codellama"

    def get_provider(self, routing: dict):
        name = routing["provider"]
        if name in self._cache:
            return self._cache[name]
        inst = self._make(name)
        self._cache[name] = inst
        return inst

    def _make(self, name: str):
        if name == "gemini":
            from rmm_cli.providers.gemini_provider import GeminiProvider
            return GeminiProvider(self.config)
        if name == "groq":
            from rmm_cli.providers.groq_provider import GroqProvider
            return GroqProvider(self.config)
        if name == "deepseek":
            from rmm_cli.providers.deepseek_provider import DeepSeekProvider
            return DeepSeekProvider(self.config)
        if name == "huggingface":
            from rmm_cli.providers.huggingface_provider import HuggingFaceProvider
            return HuggingFaceProvider(self.config)
        if name == "ollama":
            from rmm_cli.providers.ollama_provider import OllamaProvider
            return OllamaProvider(self.config)
        raise ValueError(f"Unknown provider: {name}")

    async def complete(self, task: str, prompt: str, system: str = "", force: Optional[str] = None) -> str:
        routing = self.route(task, force)
        provider = self.get_provider(routing)
        return await provider.complete(
            model=routing["model"],
            prompt=prompt,
            system=system,
            temperature=routing.get("temperature", 0.3),
            max_tokens=routing.get("max_tokens", routing.get("num_predict", 4096)),
        )
