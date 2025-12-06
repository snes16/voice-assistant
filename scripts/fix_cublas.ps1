# Скрипт для исправления проблемы с cublas64_12.dll
# Создает копии библиотек CUDA 11.8 как CUDA 12.x для совместимости

$torchLib = "$env:LOCALAPPDATA\Programs\Python\Python313\Lib\site-packages\torch\lib"

Write-Host "🔍 Проверка библиотек CUDA..." -ForegroundColor Cyan

if (-not (Test-Path $torchLib)) {
    Write-Host "❌ Путь к torch lib не найден: $torchLib" -ForegroundColor Red
    exit 1
}

# Создаем копии библиотек для совместимости с CUDA 12.x
$libs = @(
    @{src="cublas64_11.dll"; dst="cublas64_12.dll"},
    @{src="cublasLt64_11.dll"; dst="cublasLt64_12.dll"}
)

$created = 0
foreach ($lib in $libs) {
    $srcPath = Join-Path $torchLib $lib.src
    $dstPath = Join-Path $torchLib $lib.dst
    
    if (Test-Path $srcPath) {
        if (-not (Test-Path $dstPath)) {
            Copy-Item $srcPath $dstPath -Force
            Write-Host "✅ Создана копия: $($lib.src) -> $($lib.dst)" -ForegroundColor Green
            $created++
        } else {
            Write-Host "ℹ️  Файл уже существует: $($lib.dst)" -ForegroundColor Yellow
        }
    } else {
        Write-Host "⚠️  Исходный файл не найден: $($lib.src)" -ForegroundColor Yellow
    }
}

if ($created -gt 0) {
    Write-Host "`n✅ Исправление применено! Создано файлов: $created" -ForegroundColor Green
    Write-Host "`n⚠️  ВАЖНО: Это временное решение." -ForegroundColor Yellow
    Write-Host "Для полной совместимости рекомендуется переустановить PyTorch с CUDA 12.1:" -ForegroundColor Yellow
    Write-Host "pip uninstall torch torchaudio torchvision -y" -ForegroundColor White
    Write-Host "pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu121" -ForegroundColor White
} else {
    Write-Host "`nℹ️  Все необходимые файлы уже существуют." -ForegroundColor Cyan
}

Write-Host "`n🧪 Проверка:" -ForegroundColor Cyan
Write-Host "python scripts/test_cudnn.py" -ForegroundColor White

