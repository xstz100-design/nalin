# 启动 WhatsApp + Nalin 智能回复系统
# Start WhatsApp + Nalin Smart Reply System

param(
    [string]$Account = "account_1",
    [int]$Port = 18789
)

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "WhatsApp + Nalin Integration" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check Nalin
Write-Host "Checking Nalin..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop
    if ($response.StatusCode -eq 200) {
        Write-Host "OK - Nalin running" -ForegroundColor Green
    } else {
        Write-Host "ERROR - Nalin health check failed" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "ERROR - Nalin not running" -ForegroundColor Red
    Write-Host "Start: python -m aworld.examples.nalin_chatbot.nalin_api_server" -ForegroundColor Yellow
    exit 1
}

# Check OpenClaw (optional)
Write-Host "Checking OpenClaw..." -ForegroundColor Yellow
try {
    $null = Invoke-WebRequest -Uri "http://localhost:$Port/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
    Write-Host "OK - OpenClaw running on port $Port" -ForegroundColor Green
} catch {
    Write-Host "WARNING - OpenClaw not responding" -ForegroundColor Yellow
    Write-Host "Start: .\start_openclaw_personal.ps1 (port 18789)" -ForegroundColor Gray
    Write-Host "    or .\start_openclaw_work.ps1 (port 18790)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Starting WhatsApp agent..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop" -ForegroundColor Gray
Write-Host ""

python whatsapp_nalin_openclaw.py $Account $Port
