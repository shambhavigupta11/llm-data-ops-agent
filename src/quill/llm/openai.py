"""OpenAI API client — uses the Chat Completions API.

Pricing applies — see https://openai.com/api/pricing. Get API key at
https://platform.openai.com/api-keys.
"""

import json
import os

import requests

from quill.llm.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    provider_name = "openai"
    default_model = "gpt-4o-mini"

    BASE_URL = "https://api.openai.com/v1/chat/completions"

    def __init__(self, model: str | None = None, api_key: str | None = None):
        super().__init__(model=model or os.environ.get("OPENAI_MODEL"))
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set in environment.")

    def complete(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "temperature": temperature,
            "messages": messages,
            "response_format": {"type": "json_object"},
        }

        resp = requests.post(self.BASE_URL, headers=headers, data=json.dumps(payload), timeout=60)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
