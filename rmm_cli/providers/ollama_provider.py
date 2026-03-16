"""Ollama Provider"""
import asyncio
import requests
from rmm_cli.providers.base_provider import BaseProvider
from rmm_cli.logger import get_logger
logger = get_logger(__name__)

class OllamaProvider(BaseProvider):
    def __init__(self, config):
        super().__init__(config)
        self.host = config.get_ollama_host()

    async def complete(self, model, prompt, system="", temperature=0.5, max_tokens=4096) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {"model": model, "messages": messages, "stream": False, "options": {"temperature": temperature, "num_predict": max_tokens}}
        try:
            r = await asyncio.to_thread(requests.post, f"{self.host}/api/chat", json=payload, timeout=300)
        except requests.exceptions.ConnectionError:
            raise RuntimeError(f"Cannot connect to Ollama at {self.host}. Run: ollama serve")
        if r.status_code != 200:
            raise RuntimeError(f"Ollama {r.status_code}: {r.text[:200]}")
        return r.json()["message"]["content"]
