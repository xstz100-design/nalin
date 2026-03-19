# WhatsApp + Nalin Auto-Reply System
# Quick Start Script

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  WhatsApp + Nalin Auto-Reply System" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker Ollama
Write-Host "Checking Docker Ollama..." -ForegroundColor Yellow
$dockerOllama = docker ps | Select-String "ollama"
if ($dockerOllama) {
    Write-Host "OK: Ollama container running" -ForegroundColor Green
} else {
    Write-Host "WARNING: Ollama container not found" -ForegroundColor Red
    Write-Host "Start it with: docker start ollama" -ForegroundColor Yellow
}
Write-Host ""

# Check if Nalin API is running
Write-Host "Checking Nalin API (port 8002)..." -ForegroundColor Yellow
$nalinPort = netstat -ano | Select-String ":8002.*LISTENING"
if ($nalinPort) {
    Write-Host "OK: Nalin API already running" -ForegroundColor Green
    $startNalin = $false
} else {
    Write-Host "Nalin API not running" -ForegroundColor Yellow
    $response = Read-Host "Start Nalin API now? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y' -or $response -eq '') {
        $startNalin = $true
    } else {
        Write-Host "WARNING: WhatsApp integration requires Nalin API" -ForegroundColor Red
        $startNalin = $false
    }
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Starting Services" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Start Nalin API if needed
if ($startNalin) {
    Write-Host "Starting Nalin API server..." -ForegroundColor Green
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python -m aworld.examples.nalin_chatbot.nalin_api_simple" -WindowStyle Minimized
    Start-Sleep -Seconds 5
    Write-Host "Nalin API started (minimized window)" -ForegroundColor Green
    Write-Host ""
}

# Show account options
Write-Host "Select WhatsApp account:" -ForegroundColor Cyan
Write-Host "  1 - Personal Account (port 18789)" -ForegroundColor White
Write-Host "  2 - Work Account (port 18790)" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Choice (1 or 2)"

if ($choice -eq "2") {
    $accountId = "account_work"
    $port = 18790
    Write-Host "Selected: Work Account" -ForegroundColor Green
} else {
    $accountId = "account_personal"
    $port = 18789
    Write-Host "Selected: Personal Account" -ForegroundColor Green
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Starting WhatsApp Integration" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Account: $accountId" -ForegroundColor White
Write-Host "OpenClaw Port: $port" -ForegroundColor White
Write-Host "Nalin API: http://localhost:8002" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

Set-Location $PSScriptRoot
python whatsapp_nalin_openclaw.py $accountId $port
