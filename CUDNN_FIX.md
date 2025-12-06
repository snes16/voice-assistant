# Исправление проблемы cuDNN DLL

## Проблема
```
Could not locate cudnn_ops64_9.dll. Please make sure it is in your library path!
Invalid handle. Cannot load symbol cudnnCreateTensorDescriptor
```

## Решение

### ✅ Что уже сделано:

1. **Путь добавлен в PATH пользователя** - DLL файлы cuDNN теперь доступны системе
2. **Код обновлен** - `stt/whisper_engine.py` и `services/pipeline.py` автоматически добавляют путь к torch lib в PATH перед использованием CUDA

### 🔄 Что нужно сделать:

**ВАЖНО: Перезапустите терминал/IDE!**

Изменения в PATH применяются только после перезапуска:
1. Закройте текущий терминал/IDE
2. Откройте новый терминал
3. Активируйте виртуальное окружение (если используете)
4. Запустите команду снова

### 🧪 Проверка:

```powershell
# Проверка CUDA и cuDNN
python scripts/test_cudnn.py

# Тест голосового ассистента
python -m scripts.run_cli listen
```

### 📝 Если проблема сохраняется:

1. **Проверьте PATH вручную:**
   ```powershell
   $env:Path -split ';' | Select-String "torch"
   ```
   Должен показать путь к `torch\lib`

2. **Добавьте путь вручную для текущей сессии:**
   ```powershell
   $env:Path += ";$env:LOCALAPPDATA\Programs\Python\Python313\Lib\site-packages\torch\lib"
   ```

3. **Перезагрузите компьютер** - иногда это необходимо для полного применения изменений PATH

### ✅ Ожидаемый результат:

После перезапуска терминала ошибка cuDNN должна исчезнуть, и все модели будут работать на GPU (RTX 3060 Laptop).

