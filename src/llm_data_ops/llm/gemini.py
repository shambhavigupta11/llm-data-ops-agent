"""Gemini API client — Google's free-tier LLM.

Free tier: 15 req/min, 1500 req/day, 1M tokens/min. No credit card required.
Get API key at https://aistudio.google.com/apikey.
"""

import os

import requests

from llm_data_ops.llm.base import BaseLLMClient


class GeminiClient(BaseLLMClient):
    provider_name = "gemini"
    default_model = "gemini-2.0-flash"

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(self, model: str | None = None, api_key: str | None = None):
        super().__init__(model=model or os.environ.get("GEMINI_MODEL"))
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set in environment.")

    def complete(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        url = f"{self.BASE_URL}/{self.model}:generateContent"
        params = {"key": self.api_key}

        contents = []
        if system:
            contents.append({"role": "user", "parts": [{"text": f"System instructions:\n{system}"}]})
            contents.append({"role": "model", "parts": [{"text": "Understood."}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json",
            },
        }

        resp = requests.post(url, params=params, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
