"""OpenAI API client (stub — Phase 2).

Will use the openai SDK. OPENAI_API_KEY required.
"""

from llm_data_ops.llm.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    provider_name = "openai"
    default_model = "gpt-4o-mini"

    def complete(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        raise NotImplementedError("OpenAI provider lands in Phase 2.")
