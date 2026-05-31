"""Provider factory — selects an LLM client by env var or explicit name."""

import os

from llm_data_ops.llm.base import BaseLLMClient
from llm_data_ops.llm.claude import ClaudeClient
from llm_data_ops.llm.gemini import GeminiClient
from llm_data_ops.llm.openai import OpenAIClient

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
