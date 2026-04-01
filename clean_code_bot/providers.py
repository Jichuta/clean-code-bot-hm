"""LLM provider abstraction for OpenAI and Groq."""

from typing import List, Dict, Any
from openai import OpenAI

from .config import config


class LLMProvider:
    """Base class for LLM providers."""

    def call(self, messages: List[Dict[str, str]]) -> str:
        raise NotImplementedError


class OpenAIProvider(LLMProvider):
    """OpenAI provider using the official SDK."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def call(self, messages: List[Dict[str, str]]) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
        )
        return response.choices[0].message.content


class GroqProvider(LLMProvider):
    """Groq provider using OpenAI-compatible API."""

    BASE_URL = "https://api.groq.com/openai/v1"

    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.client = OpenAI(
            api_key=api_key,
            base_url=self.BASE_URL,
        )
        self.model = model

    def call(self, messages: List[Dict[str, str]]) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
        )
        return response.choices[0].message.content


def get_provider(provider_name: str | None = None) -> LLMProvider:
    """Factory function to get the appropriate LLM provider.

    Args:
        provider_name: 'openai' or 'groq', or None for config default

    Returns:
        Configured LLMProvider instance

    Raises:
        ValueError: If provider not configured
    """
    if provider_name is None:
        provider_name = config.PROVIDER

    if provider_name == "openai":
        if not config.OPENAI_API_KEY:
            raise ValueError(
                "OpenAI API key not set. "
                "Set OPENAI_API_KEY environment variable or in .env file."
            )
        return OpenAIProvider(
            api_key=config.OPENAI_API_KEY,
            model=config.OPENAI_MODEL,
        )

    elif provider_name == "groq":
        if not config.GROQ_API_KEY:
            raise ValueError(
                "Groq API key not set. "
                "Set GROQ_API_KEY environment variable or in .env file."
            )
        return GroqProvider(
            api_key=config.GROQ_API_KEY,
            model=config.GROQ_MODEL,
        )

    else:
        raise ValueError(f"Unknown provider: {provider_name}")


def call_llm(messages: List[Dict[str, str]], provider_name: str | None = None) -> str:
    """Convenience function to call the LLM.

    Args:
        messages: List of message dictionaries
        provider_name: Provider to use

    Returns:
        LLM response text
    """
    provider = get_provider(provider_name)
    return provider.call(messages)
