"""Provider-agnostic LLM client layer."""

from llm_data_ops.llm.factory import get_llm_client

__all__ = ["get_llm_client"]
