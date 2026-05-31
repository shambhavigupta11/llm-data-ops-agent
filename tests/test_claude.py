"""Tests for the Claude API client (mocked HTTP)."""

import os
from unittest.mock import Mock, patch

import pytest

from quill.llm.claude import ClaudeClient


def test_claude_raises_without_api_key():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
            ClaudeClient()


@patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake-key"})
@patch("quill.llm.claude.requests.post")
def test_claude_complete_parses_response(mock_post):
    mock_post.return_value = Mock(
        status_code=200,
        json=lambda: {"content": [{"type": "text", "text": "Hello from Claude."}]},
    )
    mock_post.return_value.raise_for_status = Mock()

    client = ClaudeClient()
    result = client.complete(prompt="Say hi.", system="Be brief.")
    assert result == "Hello from Claude."

    payload = mock_post.call_args.kwargs["data"]
    assert "claude-sonnet-4-6" in payload
    assert "Say hi." in payload
