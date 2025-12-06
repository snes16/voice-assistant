from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from dotenv import load_dotenv


@dataclass
class STTConfig:
    engine: str = "whisper"
    model_size: str = "small"
    device: str = "auto"
    compute_type: str = "int8_float16"


@dataclass
class LLMConfig:
    base_url: str = "http://127.0.0.1:11434"
    model: str = "gpt-oss"
    timeout: int = 120
    api_key: Optional[str] = None
    system_prompt: str = "You are a helpful Russian voice assistant."
    max_history: int = 8


@dataclass
class TTSConfig:
    engine: str = "silero"
    speaker: str = "aidar"
    sample_rate: int = 48000


@dataclass
class PipelineConfig:
    stt: STTConfig = field(default_factory=STTConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    audio_dir: Path = field(default_factory=lambda: Path("data") / "tmp_audio")


def _build_dataclass(cls, data: Dict[str, Any]):
    return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})


def load_settings(config_path: Path | None = None) -> PipelineConfig:
    """Load settings from yaml + environment."""
    load_dotenv()
    config_path = config_path or Path("config/settings.yaml")
    if not config_path.exists():
        config_path = Path("config/settings.example.yaml")
    raw: Dict[str, Any] = {}
    if config_path.exists():
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}

    stt_cfg = _build_dataclass(STTConfig, raw.get("stt", {}))
    llm_cfg = _build_dataclass(LLMConfig, raw.get("llm", {}))
    tts_cfg = _build_dataclass(TTSConfig, raw.get("tts", {}))

    audio_dir = raw.get("audio_dir")
    audio_path = Path(audio_dir) if audio_dir else PipelineConfig().audio_dir
    audio_path.mkdir(parents=True, exist_ok=True)
    return PipelineConfig(
        stt=stt_cfg,
        llm=llm_cfg,
        tts=tts_cfg,
        audio_dir=audio_path,
    )


