from __future__ import annotations

import os
from collections import deque
from pathlib import Path
from typing import Deque, Optional, Tuple

# Исправление проблемы с cuDNN DLL для Windows
# Добавляем путь к torch lib в PATH до импорта модулей, использующих CUDA
try:
    import torch
    torch_lib_path = os.path.join(os.path.dirname(torch.__file__), "lib")
    if torch_lib_path not in os.environ.get("PATH", ""):
        os.environ["PATH"] = torch_lib_path + os.pathsep + os.environ.get("PATH", "")
except ImportError:
    pass  # Если torch не установлен, пропускаем

from config.settings import PipelineConfig, load_settings
from llm.base import Message
from llm.gpt_oss_client import GPTOssClient
from stt.whisper_engine import WhisperSTTEngine
from tts.silero_engine import SileroTTSEngine


class VoicePipeline:
    """High-level orchestrator that chains STT -> LLM -> TTS."""

    def __init__(self, config: Optional[PipelineConfig] = None) -> None:
        self.config = config or load_settings()
        self.stt = self._build_stt()
        self.llm = self._build_llm()
        self.tts = self._build_tts()
        self.history: Deque[Message] = deque(maxlen=self.config.llm.max_history)
        self._seed_system_prompt()

    def _seed_system_prompt(self) -> None:
        if self.config.llm.system_prompt:
            self.history.append(
                {"role": "system", "content": self.config.llm.system_prompt}
            )

    def _build_stt(self):
        if self.config.stt.engine == "whisper":
            return WhisperSTTEngine(
                model_size=self.config.stt.model_size,
                device=self.config.stt.device,
                compute_type=self.config.stt.compute_type,
                language="ru",
            )
        raise ValueError(f"Unknown STT engine: {self.config.stt.engine}")

    def _build_llm(self):
        return GPTOssClient(
            base_url=self.config.llm.base_url,
            model=self.config.llm.model,
            timeout=self.config.llm.timeout,
            api_key=self.config.llm.api_key,
        )

    def _build_tts(self):
        if self.config.tts.engine == "silero":
            return SileroTTSEngine(
                speaker=self.config.tts.speaker,
                sample_rate=self.config.tts.sample_rate,
            )
        raise ValueError(f"Unknown TTS engine: {self.config.tts.engine}")

    def reset(self) -> None:
        self.history.clear()
        self._seed_system_prompt()
        self.llm.reset()

    def process_audio(
        self,
        audio_path: Path,
        response_audio_path: Optional[Path] = None,
    ) -> Tuple[str, str, Optional[Path]]:
        """Run the full pipeline on a recorded audio file."""
        user_text = self.stt.transcribe(audio_path)
        return self._respond(user_text, response_audio_path)

    def process_text(
        self,
        user_text: str,
        response_audio_path: Optional[Path] = None,
    ) -> Tuple[str, str, Optional[Path]]:
        """Allow quick iteration without recording audio."""
        return self._respond(user_text, response_audio_path)

    def _respond(
        self,
        user_text: str,
        response_audio_path: Optional[Path],
    ) -> Tuple[str, str, Optional[Path]]:
        self.history.append({"role": "user", "content": user_text})
        assistant_reply = self.llm.generate(self.history)
        self.history.append({"role": "assistant", "content": assistant_reply})

        audio_file = None
        if response_audio_path:
            response_audio_path.parent.mkdir(parents=True, exist_ok=True)
            audio_file = self.tts.synthesize(assistant_reply, response_audio_path)
        return user_text, assistant_reply, audio_file


