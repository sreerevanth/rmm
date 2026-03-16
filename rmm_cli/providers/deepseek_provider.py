"""DeepSeek Provider"""
import asyncio
import requests
from rmm_cli.providers.base_provider import BaseProvider
from rmm_cli.logger import get_logger
logger = get_logger(__name__)
BASE = "https://api.deepseek.com/v1"

class DeepSeekProvider(BaseProvider):
    def __init__(self, config):
        super().__init__(config)
        self.api_key = config.get_api_key("deepseek")

    async def complete(self, model, prompt, system="", temperature=0.2, max_tokens=8192) -> str:
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY not set")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens, "stream": False}
        r = await asyncio.to_thread(requests.post, f"{BASE}/chat/completions", headers=headers, json=payload, timeout=120)
        if r.status_code != 200:
            raise RuntimeError(f"DeepSeek {r.status_code}: {r.text[:200]}")
        return r.json()["choices"][0]["message"]["content"]
