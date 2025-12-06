from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class TextToSpeechEngine(ABC):
    """Abstract base class for TTS engines."""

    @abstractmethod
    def synthesize(self, text: str, output_path: Path) -> Path:
        """Generate speech audio for the provided text."""
        raise NotImplementedError


