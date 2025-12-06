# Скрипт для установки PyTorch с поддержкой CUDA
# Для RTX 3060 Laptop рекомендуется CUDA 11.8 или 12.1

Write-Host "Установка PyTorch с поддержкой CUDA..." -ForegroundColor Green

# Проверяем версию CUDA (если установлена)
$cudaVersion = $null
if (Test-Path "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA") {
    $cudaDirs = Get-ChildItem "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA" | Sort-Object Name -Descending
    if ($cudaDirs) {
        $cudaVersion = $cudaDirs[0].Name
        Write-Host "Обнаружена CUDA версии: $cudaVersion" -ForegroundColor Yellow
    }
}

Write-Host "`nВыберите версию CUDA для PyTorch:" -ForegroundColor Cyan
Write-Host "1. CUDA 12.1 (рекомендуется для новых установок)"
Write-Host "2. CUDA 11.8 (стабильная версия)"
Write-Host "3. Автоматический выбор на основе установленной CUDA"

$choice = Read-Host "Введите номер (1-3)"

if ($choice -eq "1") {
    $cudaVersion = "12.1"
    Write-Host "Установка PyTorch с CUDA 12.1..." -ForegroundColor Green
    pip uninstall torch torchaudio torchvision -y
    pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu121
}
elseif ($choice -eq "2") {
    $cudaVersion = "11.8"
    Write-Host "Установка PyTorch с CUDA 11.8..." -ForegroundColor Green
    pip uninstall torch torchaudio torchvision -y
    pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu118
}
else {
    if ($cudaVersion) {
        Write-Host "Попытка установить PyTorch для CUDA $cudaVersion..." -ForegroundColor Yellow
        pip uninstall torch torchaudio torchvision -y
        pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu121
    }
    else {
        Write-Host "CUDA не обнаружена. Устанавливаю PyTorch с CUDA 12.1..." -ForegroundColor Yellow
        pip uninstall torch torchaudio torchvision -y
        pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu121
    }
}

Write-Host "`nПроверка установки..." -ForegroundColor Green
python scripts/check_cuda.py

Write-Host "`nЕсли CUDA все еще недоступна:" -ForegroundColor Yellow
Write-Host "1. Убедитесь, что установлены драйверы NVIDIA (последняя версия)"
Write-Host "2. Установите CUDA Toolkit с https://developer.nvidia.com/cuda-downloads"
Write-Host "3. Перезагрузите компьютер после установки"

