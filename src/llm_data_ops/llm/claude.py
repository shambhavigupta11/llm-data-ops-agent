"""Claude API client (stub — Phase 2).

Will use the Anthropic SDK. ANTHROPIC_API_KEY required.
"""

from llm_data_ops.llm.base import BaseLLMClient


class ClaudeClient(BaseLLMClient):
    provider_name = "claude"
    default_model = "claude-sonnet-4-6"

    def complete(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        raise NotImplementedError("Claude provider lands in Phase 2.")
