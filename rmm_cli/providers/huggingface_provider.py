"""HuggingFace Provider"""
import asyncio
import requests
from rmm_cli.providers.base_provider import BaseProvider
from rmm_cli.logger import get_logger
logger = get_logger(__name__)
BASE = "https://api-inference.huggingface.co/models"

class HuggingFaceProvider(BaseProvider):
    def __init__(self, config):
        super().__init__(config)
        self.api_key = config.get_api_key("huggingface")

    async def complete(self, model, prompt, system="", temperature=0.3, max_tokens=2048) -> str:
        if not self.api_key:
            raise ValueError("HUGGINGFACE_API_KEY not set")
        headers = {"Authorization": f"Bearer {self.api_key}"}
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        payload = {"inputs": full_prompt, "parameters": {"max_new_tokens": max_tokens, "temperature": temperature, "return_full_text": False}}
        r = await asyncio.to_thread(requests.post, f"{BASE}/{model}", headers=headers, json=payload, timeout=120)
        if r.status_code == 503:
            await asyncio.sleep(20)
            r = await asyncio.to_thread(requests.post, f"{BASE}/{model}", headers=headers, json=payload, timeout=120)
        if r.status_code != 200:
            raise RuntimeError(f"HuggingFace {r.status_code}: {r.text[:200]}")
        data = r.json()
        if isinstance(data, list):
            return data[0].get("generated_text", "")
        return data.get("generated_text", str(data))
