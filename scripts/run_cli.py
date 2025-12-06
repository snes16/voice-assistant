from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

import typer

from services.pipeline import VoicePipeline
from stt.recorder import AudioRecorder, play_audio

app = typer.Typer(help="CLI helpers to exercise the voice assistant pipeline.")


@app.command()
def text(
    prompt: str = typer.Argument(..., help="Текст, который будет отправлен в LLM"),
    response_audio: Optional[Path] = typer.Option(
        None, "--response-audio", "-o", help="Путь для сохранения TTS ответа"
    ),
):
    """Send raw text without recording audio (useful for quick tests)."""
    pipeline = VoicePipeline()
    user_text, reply, audio_path = pipeline.process_text(prompt, response_audio)
    typer.echo(f"User: {user_text}")
    typer.echo(f"Assistant: {reply}")
    if audio_path:
        typer.echo(f"Audio saved to: {audio_path}")


@app.command()
def audio(
    audio_path: Path = typer.Argument(..., help="Путь к WAV/MP3 файлу с голосом"),
    response_audio: Optional[Path] = typer.Option(
        None, "--response-audio", "-o", help="Куда сохранить итоговый ответ"
    ),
):
    """Send prerecorded audio through the full pipeline."""
    if not audio_path.exists():
        raise typer.BadParameter(f"File not found: {audio_path}")
    pipeline = VoicePipeline()
    user_text, reply, audio_out = pipeline.process_audio(audio_path, response_audio)
    typer.echo(f"Transcript: {user_text}")
    typer.echo(f"Assistant: {reply}")
    if audio_out:
        typer.echo(f"Audio saved to: {audio_out}")


@app.command()
def listen(
    duration: Optional[float] = typer.Option(
        None, "--duration", "-d", help="Длительность записи в секундах (если не указано, запись до нажатия Enter)"
    ),
    save_input: Optional[Path] = typer.Option(
        None, "--save-input", "-s", help="Путь для сохранения записанного аудио"
    ),
    save_response: Optional[Path] = typer.Option(
        None, "--save-response", "-o", help="Путь для сохранения ответа TTS"
    ),
    play: bool = typer.Option(
        True, "--play/--no-play", help="Проигрывать ли ответ через динамики"
    ),
):
    """
    Записывает голос с микрофона, отправляет в пайплайн и проигрывает ответ.
    
    Примеры:
        # Запись до нажатия Enter
        python -m scripts.run_cli listen
        
        # Запись на 5 секунд
        python -m scripts.run_cli listen --duration 5
        
        # Без проигрывания ответа
        python -m scripts.run_cli listen --no-play
    """
    # Создаем рекордер
    recorder = AudioRecorder(sample_rate=16000)
    
    # Записываем аудио
    input_audio_path = recorder.record(duration=duration, output_path=save_input)
    
    # Обрабатываем через пайплайн
    pipeline = VoicePipeline()
    
    # Если не указан путь для ответа, создаем временный
    if save_response is None:
        from config.settings import load_settings
        config = load_settings()
        save_response = config.audio_dir / f"response_{int(time.time())}.wav"
    
    user_text, reply, response_audio = pipeline.process_audio(
        input_audio_path, 
        save_response
    )
    
    # Выводим результаты
    typer.echo(f"\n📝 Распознанный текст: {user_text}")
    typer.echo(f"🤖 Ответ ассистента: {reply}")
    
    if response_audio:
        typer.echo(f"💾 Ответ сохранен: {response_audio}")
        
        # Проигрываем ответ, если нужно
        if play:
            try:
                play_audio(response_audio)
            except Exception as e:
                typer.echo(f"⚠️  Ошибка при воспроизведении: {e}", err=True)


if __name__ == "__main__":
    app()


