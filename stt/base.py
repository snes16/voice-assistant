from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Protocol


class SpeechToTextEngine(ABC):
    """Abstract base class for STT engines."""

    @abstractmethod
    def transcribe(self, audio_path: Path) -> str:
        """Convert speech in the provided audio file to text."""
        raise NotImplementedError


class StreamingSpeechCallback(Protocol):
    """Protocol for streaming partial transcripts."""

    def __call__(self, text: str) -> None:
        ...


