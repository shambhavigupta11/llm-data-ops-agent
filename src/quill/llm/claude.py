"""Claude API client — uses the Anthropic Messages API.

Pricing applies — see https://www.anthropic.com/pricing. Get API key at
https://console.anthropic.com/settings/keys.
"""

import json
import os

import requests

from quill.llm.base import BaseLLMClient


class ClaudeClient(BaseLLMClient):
    provider_name = "claude"
    default_model = "claude-sonnet-4-6"

    BASE_URL = "https://api.anthropic.com/v1/messages"
    API_VERSION = "2023-06-01"

    def __init__(self, model: str | None = None, api_key: str | None = None):
        super().__init__(model=model or os.environ.get("CLAUDE_MODEL"))
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment.")

    def complete(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.API_VERSION,
            "content-type": "application/json",
        }
        payload: dict = {
            "model": self.model,
            "max_tokens": 4096,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            payload["system"] = (
                f"{system}\n\nRespond with valid JSON only — no markdown code fences."
            )

        resp = requests.post(self.BASE_URL, headers=headers, data=json.dumps(payload), timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data["content"][0]["text"]
