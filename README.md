# Voice Assistant (GPT-OSS + локальные модели)

Локальный голосовой ассистент, который:

- слушает речь и превращает её в текст через Whisper (`faster-whisper`);
- ведёт диалог на базе локально развёрнутого `gpt-oss`, с возможностью дообучения;
- синтезирует ответ в речь с помощью Silero TTS;
- предоставляет CLI и готов к расширению (FastAPI/WebSocket сервис, RAG, команды ОС).

## Структура проекта

- `stt/` — движки распознавания речи (`SpeechToTextEngine`, Whisper-обёртка).
- `llm/` — слой общения с LLM (`DialogModel`, HTTP-клиент для gpt-oss).
- `tts/` — синтезаторы речи (базовый интерфейс + Silero).
- `services/` — бизнес-логика, пайплайны, память диалога.
- `scripts/` — вспомогательные CLI/Utils (`run_cli.py`).
- `config/` — конфиги и пример `settings.example.yaml`.
- `data/` — локальные данные (`finetune`, `knowledge`, временное аудио).

## Быстрый старт

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e .
copy config\settings.example.yaml config\settings.yaml
python -m scripts.run_cli text "Привет!"
```

> Для полноценного голосового потока нужен локальный gpt-oss сервер (`/v1/chat/completions`), а также установленный `ffmpeg` и рабочий микрофон/аудиофайлы.

## Архитектура пайплайна

1. **STT (`stt.whisper_engine.WhisperSTTEngine`)** — грузит модель `faster-whisper`, обрабатывает аудио, уведомляет колбэки о промежуточных сегментах.
2. **LLM (`llm.gpt_oss_client.GPTOssClient`)** — общается с gpt-oss через REST/stream, поддерживает историю и промпт системы.
3. **TTS (`tts.silero_engine.SileroTTSEngine`)** — Torch Hub + Silero, создаёт ответный WAV.
4. **Оркестратор (`services.pipeline.VoicePipeline`)** — связывает всё вместе, хранит историю, умеет работать с текстом или аудио, экспортирует ответ.

! В `scripts/run_cli.py` доступны команды:
- `text` — отправить текст напрямую в LLM (удобно для разработки).
- `audio` — прогнать заранее записанный WAV/MP3 через весь пайплайн.

## Дальнейшие шаги

- **Сбор данных для fine-tune**: создать JSONL с интеракциями, добавить скрипты подготовки (`notebooks/`).
- **Файнтюнинг gpt-oss**: настроить LoRA/QLoRA пайплайн (Axolotl/PEFT), хранить веса в `checkpoints/`.
- **Реальный ввод/вывод**: добавить модуль записи/прослушивания (sounddevice) + FastAPI сервис.
- **RAG и память**: интегрировать Chroma/FAISS для локальных документов, расширить `services/pipeline.py`.
- **Тесты**: покрыть модульными тестами конфиги, клиенты, пайплайны; добавить smoke-тесты для аудио-файлов.

## Требования

- Python 3.10+
- GPU (желательно) для Whisper/LLM, но возможен CPU режим.
- Установленный `ffmpeg` и Torch с поддержкой CUDA (если доступно).

Готов продолжать развитие — уточняйте, какие части приоритетны (запись микрофона, FastAPI, RAG, пайплайн дообучения и т. д.). 

