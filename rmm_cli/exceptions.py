"""RMM Custom Exceptions"""


class RMMError(Exception):
    """Base RMM exception."""
    pass


class ProviderError(RMMError):
    """Raised when an AI provider call fails."""
    def __init__(self, provider: str, message: str):
        self.provider = provider
        super().__init__(f"[{provider}] {message}")


class NoProviderError(RMMError):
    """Raised when no provider is configured."""
    def __init__(self):
        super().__init__(
            "No AI provider configured. Run setup wizard or set API keys in .env\n"
            "Available providers: Gemini, Groq, DeepSeek, HuggingFace, Ollama"
        )


class PlanError(RMMError):
    """Raised when planning fails."""
    pass


class ToolError(RMMError):
    """Raised when a tool operation fails."""
    def __init__(self, tool: str, message: str):
        self.tool = tool
        super().__init__(f"[{tool}] {message}")


class BlockedCommandError(ToolError):
    """Raised when a dangerous command is blocked."""
    def __init__(self, command: str):
        super().__init__("terminal", f"Blocked unsafe command: {command}")
