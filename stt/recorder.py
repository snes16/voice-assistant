from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd
import soundfile as sf


class AudioRecorder:
    """Записывает аудио с микрофона в файл."""

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        dtype: str = "float32",
    ) -> None:
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype

    def record(
        self,
        duration: Optional[float] = None,
        output_path: Optional[Path] = None,
    ) -> Path:
        """
        Записывает аудио с микрофона.
        
        Args:
            duration: Длительность записи в секундах. Если None, запись до нажатия Enter.
            output_path: Путь для сохранения файла. Если None, создается временный файл.
        
        Returns:
            Path к сохраненному аудио файлу.
        """
        if output_path is None:
            output_path = Path(f"data/tmp_audio/recording_{int(time.time())}.wav")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if duration is None:
            # Интерактивная запись до нажатия Enter
            print("🎤 Запись началась. Нажмите Enter для остановки...")
            recording = []
            
            def callback(indata, frames, time_info, status):
                if status:
                    print(f"⚠️  Ошибка записи: {status}", file=sys.stderr)
                recording.append(indata.copy())
            
            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                callback=callback,
            )
            
            with stream:
                input()  # Ждем нажатия Enter
            
            # Объединяем все записи
            audio_data = np.concatenate(recording, axis=0)
        else:
            # Запись на фиксированное время
            print(f"🎤 Запись {duration} секунд...")
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
            )
            sd.wait()  # Ждем окончания записи
        
        # Сохраняем в WAV файл
        self._save_wav(audio_data, output_path)
        print(f"✅ Аудио сохранено: {output_path}")
        return output_path

    def _save_wav(self, audio_data: np.ndarray, output_path: Path) -> None:
        """Сохраняет аудио данные в WAV файл."""
        # Нормализуем данные, если нужно
        if audio_data.dtype != np.float32:
            if audio_data.dtype == np.int16:
                audio_data = audio_data.astype(np.float32) / 32768.0
            else:
                audio_data = audio_data.astype(np.float32)
        
        # Обеспечиваем правильную форму: (samples,) или (samples, channels)
        if audio_data.ndim == 1:
            pass  # Уже правильная форма
        elif audio_data.ndim == 2 and audio_data.shape[1] == 1:
            audio_data = audio_data.squeeze(1)
        
        sf.write(str(output_path), audio_data, self.sample_rate)


def play_audio(audio_path: Path) -> None:
    """
    Проигрывает аудио файл через динамики.
    
    Args:
        audio_path: Путь к аудио файлу.
    """
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    print(f"🔊 Воспроизведение: {audio_path.name}")
    
    # Загружаем аудио файл
    data, sample_rate = sf.read(str(audio_path))
    
    # Проигрываем
    sd.play(data, samplerate=sample_rate)
    sd.wait()  # Ждем окончания воспроизведения
    print("✅ Воспроизведение завершено")

