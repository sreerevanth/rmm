"""Gemini Provider"""
import asyncio
import requests
from rmm_cli.providers.base_provider import BaseProvider
from rmm_cli.logger import get_logger
logger = get_logger(__name__)
BASE = "https://generativelanguage.googleapis.com/v1beta/models"

class GeminiProvider(BaseProvider):
    def __init__(self, config):
        super().__init__(config)
        self.api_key = config.get_api_key("gemini")

    async def complete(self, model, prompt, system="", temperature=0.7, max_tokens=8192) -> str:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")
        url = f"{BASE}/{model}:generateContent?key={self.api_key}"
        text = f"{system}\n\n{prompt}" if system else prompt
        payload = {
            "contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        r = await asyncio.to_thread(requests.post, url, json=payload, timeout=120)
        if r.status_code != 200:
            raise RuntimeError(f"Gemini {r.status_code}: {r.text[:200]}")
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
