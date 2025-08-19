from collections.abc import Iterator
from typing import Any, Protocol

import anthropic

DEFAULT_MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = (
    "You solve Python programming problems. Reply with one complete solution "
    "in a single ```python fenced block. Do not include tests or example usage."
)


class Generator(Protocol):
    model: str

    def generate(self, prompt: str) -> str: ...


class AnthropicGenerator:
    """Asks a Claude model for one solution per call."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        temperature: float = 0.8,
        max_tokens: int = 2048,
        client: Any = None,
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = client if client is not None else anthropic.Anthropic()

    def generate(self, prompt: str) -> str:
        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in message.content if block.type == "text")


class ScriptedGenerator:
    """Replays canned replies in order. Used by the tests."""

    def __init__(self, replies: list[str], model: str = "scripted") -> None:
        self.model = model
        self._replies: Iterator[str] = iter(replies)

    def generate(self, prompt: str) -> str:
        return next(self._replies)
