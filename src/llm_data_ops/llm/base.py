"""Abstract base class for all LLM providers."""

from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    """Provider-agnostic LLM client interface."""

    provider_name: str = "base"
    default_model: str = ""

    def __init__(self, model: str | None = None):
        self.model = model or self.default_model

    @abstractmethod
    def complete(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        """Send a prompt to the LLM and return the response text."""
