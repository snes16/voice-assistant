# Скрипт для исправления проблемы с cuDNN DLL
# Добавляет путь к библиотекам PyTorch в PATH

$torchLibPath = "$env:LOCALAPPDATA\Programs\Python\Python313\Lib\site-packages\torch\lib"

Write-Host "🔍 Проверка наличия cuDNN библиотек..." -ForegroundColor Cyan
if (Test-Path "$torchLibPath\cudnn_ops64_9.dll") {
    Write-Host "✅ Файлы cuDNN найдены в: $torchLibPath" -ForegroundColor Green
} else {
    Write-Host "❌ Файлы cuDNN не найдены!" -ForegroundColor Red
    exit 1
}

Write-Host "`n🔧 Добавление пути в PATH пользователя..." -ForegroundColor Cyan
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

if ($currentPath -notlike "*$torchLibPath*") {
    [Environment]::SetEnvironmentVariable("Path", "$currentPath;$torchLibPath", "User")
    Write-Host "✅ Путь добавлен в PATH пользователя" -ForegroundColor Green
    Write-Host "⚠️  ВАЖНО: Перезапустите терминал/IDE для применения изменений!" -ForegroundColor Yellow
} else {
    Write-Host "✅ Путь уже присутствует в PATH" -ForegroundColor Green
}

Write-Host "`n📝 Для текущей сессии добавьте путь вручную:" -ForegroundColor Cyan
Write-Host "`$env:Path += `";$torchLibPath`"" -ForegroundColor White

Write-Host "`n🧪 Проверка работы cuDNN:" -ForegroundColor Cyan
Write-Host "python scripts/check_cuda.py" -ForegroundColor White

