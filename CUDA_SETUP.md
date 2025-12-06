# Настройка CUDA для RTX 3060 Laptop

## Проблема
У вас установлена CPU-only версия PyTorch (`2.6.0+cpu`), поэтому GPU не используется.

## Решение: Установка PyTorch с поддержкой CUDA

### Шаг 1: Проверьте драйверы NVIDIA
1. Откройте **Диспетчер устройств** → **Видеоадаптеры**
2. Убедитесь, что видна ваша RTX 3060 Laptop
3. Обновите драйверы до последней версии с [nvidia.com/drivers](https://www.nvidia.com/drivers)

### Шаг 2: Переустановите PyTorch с CUDA

**Вариант A: Автоматическая установка (рекомендуется)**
```powershell
# Запустите скрипт установки
.\scripts\install_cuda_pytorch.ps1
```

**Вариант B: Ручная установка**

Для CUDA 12.1 (рекомендуется):
```powershell
pip uninstall torch torchaudio torchvision -y
pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu121
```

Для CUDA 11.8 (если 12.1 не работает):
```powershell
pip uninstall torch torchaudio torchvision -y
pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Шаг 3: Проверка установки
```powershell
python scripts/check_cuda.py
```

Должно показать:
- `CUDA available: True`
- `GPU: NVIDIA GeForce RTX 3060 Laptop GPU` (или похожее)

### Шаг 4: Обновите конфиг
Файл `config/settings.yaml` уже настроен на `device: auto`, который автоматически использует GPU, если доступен.

### Если cuDNN все еще не работает

**Вариант 1: Установить CUDA Toolkit**
1. Скачайте CUDA Toolkit с [developer.nvidia.com/cuda-downloads](https://developer.nvidia.com/cuda-downloads)
2. Выберите версию, совместимую с вашим PyTorch (11.8 или 12.1)
3. Установите и перезагрузите компьютер
4. cuDNN обычно идет в комплекте с CUDA Toolkit

**Вариант 2: Использовать предустановленную cuDNN из PyTorch**
PyTorch с CUDA обычно включает cuDNN. Если ошибка сохраняется:
1. Убедитесь, что используете правильную версию PyTorch (с cu121 или cu118)
2. Перезагрузите компьютер после установки
3. Проверьте переменные окружения PATH

### Проверка работы GPU
После установки запустите:
```powershell
python -m scripts.run_cli text "Привет, проверка GPU"
```

Если все настроено правильно, модели будут загружаться на GPU и работать быстрее.

## Примечания

- **RTX 3060 Laptop** поддерживает CUDA Compute Capability 8.6, что совместимо с CUDA 11.8+ и 12.x
- Для Whisper на GPU рекомендуется `compute_type: float16` или `int8_float16`
- Для Silero TTS GPU ускорит синтез речи

