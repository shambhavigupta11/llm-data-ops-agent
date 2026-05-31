"""Tests for the OpenAI API client (mocked HTTP)."""

import os
from unittest.mock import Mock, patch

import pytest

from quill.llm.openai import OpenAIClient


def test_openai_raises_without_api_key():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="OPENAI_API_KEY"):
            OpenAIClient()


@patch.dict(os.environ, {"OPENAI_API_KEY": "fake-key"})
@patch("quill.llm.openai.requests.post")
def test_openai_complete_parses_response(mock_post):
    mock_post.return_value = Mock(
        status_code=200,
        json=lambda: {
            "choices": [{"message": {"role": "assistant", "content": '{"ok": true}'}}]
        },
    )
    mock_post.return_value.raise_for_status = Mock()

    client = OpenAIClient()
    result = client.complete(prompt="Return JSON.", system="JSON only.")
    assert result == '{"ok": true}'

    payload = mock_post.call_args.kwargs["data"]
    assert "gpt-4o-mini" in payload
    assert "json_object" in payload
