"""Provider factory — selects an LLM client by env var or explicit name."""

import os

from quill.llm.base import BaseLLMClient
from quill.llm.claude import ClaudeClient
from quill.llm.gemini import GeminiClient
from quill.llm.openai import OpenAIClient

_PROVIDERS: dict[str, type[BaseLLMClient]] = {
    "gemini": GeminiClient,
    "claude": ClaudeClient,
    "openai": OpenAIClient,
}


def get_llm_client(provider: str | None = None) -> BaseLLMClient:
    """Return an LLM client. Uses LLM_PROVIDER env var if provider is None."""
    name = (provider or os.environ.get("LLM_PROVIDER", "gemini")).lower()
    if name not in _PROVIDERS:
        raise ValueError(
            f"Unknown LLM provider '{name}'. Valid: {sorted(_PROVIDERS)}"
        )
    return _PROVIDERS[name]()
