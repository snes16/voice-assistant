# Исправление проблемы cublas64_12.dll

## Проблема
```
Library cublas64_12.dll is not found or cannot be loaded
```

## Причина
PyTorch установлен с CUDA 11.8 (имеет библиотеки `*_11.dll`), но некоторые библиотеки (например, `ctranslate2` в `faster-whisper`) пытаются загрузить библиотеки для CUDA 12.x (`*_12.dll`).

## ✅ Временное решение (применено)

Созданы копии библиотек CUDA 11.8 как CUDA 12.x:
- `cublas64_11.dll` → `cublas64_12.dll`
- `cublasLt64_11.dll` → `cublasLt64_12.dll`

Это должно решить проблему для большинства случаев.

## 🔄 Полное решение (рекомендуется)

Для полной совместимости лучше переустановить PyTorch с CUDA 12.1:

```powershell
# Удалить текущую версию
pip uninstall torch torchaudio torchvision -y

# Установить с CUDA 12.1
pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu121
```

**Примечание:** CUDA 12.1 может быть не доступна для вашей версии Python. В этом случае временное решение (копии библиотек) должно работать.

## 🧪 Проверка

```powershell
# Проверка CUDA
python scripts/test_cudnn.py

# Тест голосового ассистента
python -m scripts.run_cli listen
```

## 📝 Если проблема сохраняется

1. **Проверьте наличие файлов:**
   ```powershell
   Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python313\Lib\site-packages\torch\lib\cublas*12*.dll"
   ```

2. **Запустите скрипт исправления:**
   ```powershell
   .\scripts\fix_cublas.ps1
   ```

3. **Перезапустите терминал** после применения исправлений

## ✅ Ожидаемый результат

После применения исправления ошибка `cublas64_12.dll` должна исчезнуть, и все модели будут работать на GPU.

