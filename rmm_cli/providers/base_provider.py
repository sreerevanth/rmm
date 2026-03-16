"""Base Provider"""
from abc import ABC, abstractmethod
from rmm_cli.config import Config

class BaseProvider(ABC):
    def __init__(self, config: Config):
        self.config = config

    @abstractmethod
    async def complete(self, model, prompt, system="", temperature=0.3, max_tokens=4096) -> str:
        pass
