from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, List


class Message(dict):
    """Simple message structure compatible with GPT-OSS style APIs."""

    role: str
    content: str


class DialogModel(ABC):
    """Interface for dialog-capable language models."""

    @abstractmethod
    def generate(self, history: Iterable[Message]) -> str:
        """Produce the next assistant reply given the conversation history."""
        raise NotImplementedError

    @abstractmethod
    def reset(self) -> None:
        """Clear any cached state or conversation context if managed internally."""
        raise NotImplementedError


