# OpenClaw Work Account - Port 18790
# Start OpenClaw with default browser

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Starting OpenClaw Work" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Port: 18790" -ForegroundColor Yellow
Write-Host "Browser: Default System Browser" -ForegroundColor Yellow
Write-Host ""

# Check Ollama is running
Write-Host "Checking Ollama..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
    Write-Host "OK - Ollama ready" -ForegroundColor Green
} catch {
    Write-Host "WARNING - Ollama not running" -ForegroundColor Yellow
    Write-Host "OpenClaw may need Ollama for some features" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Starting OpenClaw Gateway on port 18790..." -ForegroundColor Green
Write-Host "Browser will open automatically at http://localhost:18790" -ForegroundColor Gray
Write-Host ""

# Set OpenClaw config directory for work account
$env:OPENCLAW_CONFIG_DIR = "$env:USERPROFILE\.openclaw_work"

# Check if OpenClaw is installed
if (-not (Get-Command openclaw -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR - OpenClaw not installed" -ForegroundColor Red
    Write-Host "Install with: npm i -g openclaw" -ForegroundColor Yellow
    Write-Host "Then run: openclaw onboard" -ForegroundColor Yellow
    exit 1
}

# Start OpenClaw gateway
Write-Host "Starting OpenClaw Gateway..." -ForegroundColor Cyan
openclaw gateway start
