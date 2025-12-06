from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

# Исправление проблемы с cuDNN DLL для Windows
# Добавляем путь к torch lib в PATH до импорта faster_whisper
try:
    import torch
    torch_lib_path = os.path.join(os.path.dirname(torch.__file__), "lib")
    if torch_lib_path not in os.environ.get("PATH", ""):
        os.environ["PATH"] = torch_lib_path + os.pathsep + os.environ.get("PATH", "")
except ImportError:
    pass  # Если torch не установлен, пропускаем

from stt.base import SpeechToTextEngine, StreamingSpeechCallback


class WhisperSTTEngine(SpeechToTextEngine):
    """Wrapper around faster-whisper with lazy initialization."""

    def __init__(
        self,
        model_size: str = "small",
        device: str = "auto",
        compute_type: str = "int8_float16",
        language: Optional[str] = "ru",
        callback: Optional[StreamingSpeechCallback] = None,
    ) -> None:
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.callback = callback
        self._model = None

    def _load_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel
            
            # Безопасная загрузка модели с fallback на CPU при ошибках
            device = self.device
            compute_type = self.compute_type
            
            # Если device="auto", определяем безопасно
            if device == "auto":
                device = self._get_safe_device()
            
            # Если используется CPU, используем более легкий compute_type
            if device == "cpu" and compute_type not in ["int8", "float32"]:
                compute_type = "int8"
                print("ℹ️  Для CPU используется compute_type=int8")
            
            try:
                self._model = WhisperModel(
                    self.model_size,
                    device=device,
                    compute_type=compute_type,
                )
            except Exception as e:
                # Если не удалось загрузить с CUDA, пробуем CPU
                if device != "cpu":
                    print(f"⚠️  Ошибка при загрузке модели на {device}: {e}")
                    print("🔄 Переключение на CPU...")
                    self._model = WhisperModel(
                        self.model_size,
                        device="cpu",
                        compute_type="int8",
                    )
                else:
                    raise
        return self._model
    
    def _get_safe_device(self) -> str:
        """Безопасно определяет устройство для Whisper."""
        try:
            import torch
            if torch.cuda.is_available():
                # Пробуем проверить, что CUDA действительно работает
                try:
                    test = torch.zeros(1).cuda()
                    del test
                    return "cuda"
                except Exception:
                    return "cpu"
            return "cpu"
        except Exception:
            return "cpu"

    def transcribe(self, audio_path: Path) -> str:
        model = self._load_model()
        segments, _info = model.transcribe(
            str(audio_path),
            language=self.language,
            vad_filter=True,
        )
        transcript_parts = []
        for segment in segments:
            transcript_parts.append(segment.text)
            if self.callback:
                self.callback(segment.text)
        return " ".join(transcript_parts).strip()


