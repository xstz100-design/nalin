# 一键启动 WhatsApp + Nalin + OpenClaw 完整系统
# Start complete WhatsApp system with single command

param(
    [string]$Account = "account_1",
    [int]$Port = 18789
)

Write-Host @"
╔════════════════════════════════════════╗
║  WhatsApp + Nalin Complete System      ║
║  一键启动系统                           ║
╚════════════════════════════════════════╝
"@ `
-ForegroundColor Cyan

Write-Host ""
Write-Host "  Account: $Account on port $Port" -ForegroundColor Yellow
Write-Host ""

# Step 1: Start Nalin in background
Write-Host "[1/3] Starting Nalin API..." -ForegroundColor Cyan
$nalin_process = Start-Process python -ArgumentList "-m aworld.examples.nalin_chatbot.nalin_api_server" -WorkingDirectory $PSScriptRoot -PassThru -WindowStyle Minimized -ErrorAction SilentlyContinue
if ($nalin_process) {
    Write-Host "      ✓ Nalin started (PID: $($nalin_process.Id))" -ForegroundColor Green
} else {
    Write-Host "      ✗ Failed to start Nalin" -ForegroundColor Red
}

Start-Sleep -Seconds 3

# Step 2: Start OpenClaw in background
Write-Host "[2/3] Starting OpenClaw..." -ForegroundColor Cyan
$openclaw_process = Start-Process powershell -ArgumentList "-NoProfile", "-File", "$PSScriptRoot\start_openclaw_personal.ps1" -PassThru -WindowStyle Minimized -ErrorAction SilentlyContinue
if ($openclaw_process) {
    Write-Host "      ✓ OpenClaw started (PID: $($openclaw_process.Id))" -ForegroundColor Green
} else {
    Write-Host "      ✗ Failed to start OpenClaw" -ForegroundColor Yellow
}

Start-Sleep -Seconds 2

# Step 3: Start WhatsApp agent in foreground
Write-Host "[3/3] Starting WhatsApp Agent..." -ForegroundColor Cyan
Write-Host ""
Write-Host "════════════════════════════════════════" -ForegroundColor Green
Write-Host "System Ready - Processing Messages" -ForegroundColor Green
Write-Host "════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host ""

try {
    python "$PSScriptRoot\whatsapp_nalin_openclaw.py" $Account $Port
} finally {
    # Cleanup: Stop all background processes
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    
    if ($nalin_process -and !$nalin_process.HasExited) {
        Stop-Process -Id $nalin_process.Id -Force -ErrorAction SilentlyContinue
        Write-Host "  ✓ Nalin stopped" -ForegroundColor Gray
    }
    
    if ($openclaw_process -and !$openclaw_process.HasExited) {
        Stop-Process -Id $openclaw_process.Id -Force -ErrorAction SilentlyContinue
        Write-Host "  ✓ OpenClaw stopped" -ForegroundColor Gray
    }
    
    Write-Host ""
    Write-Host "All services stopped" -ForegroundColor Green
}
