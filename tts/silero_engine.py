from __future__ import annotations

from pathlib import Path
from typing import Optional

import torch
import torchaudio

from tts.base import TextToSpeechEngine


class SileroTTSEngine(TextToSpeechEngine):
    """Wrapper around Silero TTS models hosted on Torch Hub."""

    def __init__(
        self,
        speaker: str = "aidar",
        sample_rate: int = 48000,
        device: Optional[str] = None,
    ) -> None:
        self.speaker = speaker
        self.sample_rate = sample_rate
        # Безопасное определение устройства
        if device is None:
            device = self._get_safe_device()
        self.device = device
        self._load_model()

    def _get_safe_device(self) -> str:
        """Безопасно определяет устройство с fallback на CPU при ошибках CUDA."""
        try:
            if torch.cuda.is_available():
                try:
                    test_tensor = torch.zeros(1).cuda()
                    del test_tensor
                    return "cuda"
                except Exception:
                    print("⚠️  CUDA доступна, но не работает. Используется CPU.")
                    return "cpu"
            return "cpu"
        except Exception:
            return "cpu"

    def _load_model(self) -> None:
        """Загружает модель Silero TTS используя правильный API."""
        try:
            # Маппинг простых имен на полные имена спикеров
            # Для русского языка доступны спикеры с суффиксами: aidar_v2, baya_v2, kseniya_v2 и т.д.
            speaker_map = {
                'aidar': 'aidar_v2',
                'baya': 'baya_v2',
                'kseniya': 'kseniya_v2',
                'xenia': 'kseniya_v2',  # xenia больше не доступен, используем kseniya
                'eugene': 'aidar_v2',  # eugene больше не доступен, используем aidar
            }
            
            # Преобразуем имя спикера, если нужно
            full_speaker_name = speaker_map.get(self.speaker, self.speaker)
            
            # Загружаем модель сразу с правильным спикером
            # torch.hub.load с speaker возвращает кортеж из 2 элементов: (model, example_text)
            # torch.hub.load без speaker возвращает кортеж из 5 элементов: (model, symbols, sample_rate, example_text, apply_tts)
            result = torch.hub.load(
                repo_or_dir="snakers4/silero-models",
                model="silero_tts",
                language="ru",
                speaker=full_speaker_name,
            )
            
            # Обрабатываем оба формата результата
            if isinstance(result, tuple):
                if len(result) == 2:
                    # Формат с speaker: (model, example_text)
                    self.model = result[0]
                    self.example_text = result[1]
                    # Нужно получить apply_tts отдельно
                    # Загружаем без speaker, чтобы получить apply_tts функцию
                    result_no_speaker = torch.hub.load(
                        repo_or_dir="snakers4/silero-models",
                        model="silero_tts",
                        language="ru",
                    )
                    if isinstance(result_no_speaker, tuple) and len(result_no_speaker) >= 5:
                        self.symbols = result_no_speaker[1]
                        self.sample_rate_hub = result_no_speaker[2]
                        self.apply_tts_func = result_no_speaker[4]
                    else:
                        raise RuntimeError("Не удалось получить apply_tts функцию")
                elif len(result) >= 5:
                    # Формат без speaker: (model, symbols, sample_rate, example_text, apply_tts)
                    self.model = result[0]
                    self.symbols = result[1]
                    self.sample_rate_hub = result[2]
                    self.example_text = result[3]
                    self.apply_tts_func = result[4]
                else:
                    raise RuntimeError(f"Неожиданный формат результата: кортеж из {len(result)} элементов")
            else:
                raise RuntimeError(f"Неожиданный тип результата от torch.hub.load: {type(result)}")
            
            # Проверяем, что apply_tts - это функция
            if not callable(self.apply_tts_func):
                raise RuntimeError("apply_tts не является функцией")
            
            # Перемещаем модель на нужное устройство
            if hasattr(self.model, 'to'):
                self.model = self.model.to(self.device)
                
        except Exception as e:
            raise RuntimeError(f"Не удалось загрузить Silero TTS: {e}")

    def synthesize(self, text: str, output_path: Path) -> Path:
        """Синтезирует речь из текста."""
        # apply_tts принимает: texts (list), model, sample_rate, symbols, device
        # НО для русского языка с спикером нужно использовать другой способ
        # Проверяем, есть ли параметр speaker в функции
        import inspect
        sig = inspect.signature(self.apply_tts_func)
        params = list(sig.parameters.keys())
        
        # Если есть параметр speaker, используем его
        if 'speaker' in params:
            audio = self.apply_tts_func(
                texts=[text],
                model=self.model,
                sample_rate=self.sample_rate,
                symbols=self.symbols,
                device=torch.device(self.device),
                speaker=self.speaker,
            )
        else:
            # Стандартный вызов без speaker (спикер выбирается автоматически)
            audio = self.apply_tts_func(
                texts=[text],
                model=self.model,
                sample_rate=self.sample_rate,
                symbols=self.symbols,
                device=torch.device(self.device),
            )
        
        # apply_tts возвращает список аудио для каждого текста
        # Берем первый элемент
        if isinstance(audio, list):
            audio = audio[0]
        
        # Преобразуем в тензор, если это еще не тензор
        if not isinstance(audio, torch.Tensor):
            import numpy as np
            if isinstance(audio, np.ndarray):
                audio = torch.from_numpy(audio).float()
            else:
                audio = torch.tensor(audio, dtype=torch.float32)
        
        # Убеждаемся, что аудио имеет правильную форму [channels, samples]
        if audio.dim() == 1:
            audio = audio.unsqueeze(0)
        
        # Создаем директорию, если её нет
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Сохраняем аудио
        torchaudio.save(
            filepath=str(output_path),
            src=audio,
            sample_rate=self.sample_rate,
        )
        return output_path
