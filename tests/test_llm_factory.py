"""Tests for the LLM provider factory."""

import os
from unittest.mock import patch

import pytest

from llm_data_ops.llm import get_llm_client
from llm_data_ops.llm.claude import ClaudeClient
from llm_data_ops.llm.gemini import GeminiClient
from llm_data_ops.llm.openai import OpenAIClient


@patch.dict(os.environ, {"GEMINI_API_KEY": "fake-key", "LLM_PROVIDER": "gemini"}, clear=False)
def test_factory_returns_gemini_by_default():
    client = get_llm_client()
    assert isinstance(client, GeminiClient)


@patch.dict(os.environ, {"GEMINI_API_KEY": "fake-key"}, clear=False)
def test_factory_returns_gemini_when_unset():
    os.environ.pop("LLM_PROVIDER", None)
    client = get_llm_client()
    assert isinstance(client, GeminiClient)


def test_factory_returns_claude_when_selected():
    client = get_llm_client(provider="claude")
    assert isinstance(client, ClaudeClient)


def test_factory_returns_openai_when_selected():
    client = get_llm_client(provider="openai")
    assert isinstance(client, OpenAIClient)


def test_factory_raises_on_unknown_provider():
    with pytest.raises(ValueError, match="Unknown LLM provider"):
        get_llm_client(provider="palm")


def test_gemini_client_raises_without_api_key():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="GEMINI_API_KEY"):
            GeminiClient()
