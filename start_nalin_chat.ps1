# Nalin Startup Script
# Check and start necessary services

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Nalin Interactive Chat - Startup Check" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check if Ollama is running
$ollamaProcess = Get-Process -Name "ollama" -ErrorAction SilentlyContinue
if (!$ollamaProcess) {
    Write-Host "WARNING: Ollama is not running" -ForegroundColor Yellow
    Write-Host "Nalin requires Ollama to run local LLM models" -ForegroundColor Yellow
    Write-Host ""
    
    $response = Read-Host "Start Ollama now? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y' -or $response -eq '') {
        Write-Host "Starting Ollama..." -ForegroundColor Green
        Start-Process "ollama" -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 3
        Write-Host "OK: Ollama started" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "WARNING: Without Ollama, Nalin will not work properly" -ForegroundColor Red
        Write-Host "Press any key to continue..." -ForegroundColor Yellow
        $null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
    }
} else {
    Write-Host "OK: Ollama is running (PID: $($ollamaProcess.Id))" -ForegroundColor Green
    Write-Host ""
}

# Check for required models
Write-Host "Checking Ollama models..." -ForegroundColor Cyan
$models = ollama list 2>&1
if ($models -match "llama") {
    Write-Host "OK: Found LLaMA model" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "WARNING: LLaMA model not found" -ForegroundColor Yellow
    Write-Host "Nalin may need the following models:" -ForegroundColor Yellow
    Write-Host "  - llama3:latest or llama3.1:latest" -ForegroundColor Yellow
    Write-Host "  - qwen2.5:latest" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Tip: Use 'ollama pull llama3' to install models" -ForegroundColor Yellow
    Write-Host ""
}

# Start Nalin
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Starting Nalin Interactive Chat" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

Set-Location $PSScriptRoot
python nalin_chat_interactive.py

Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
