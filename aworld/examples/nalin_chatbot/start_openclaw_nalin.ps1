# OpenClaw + Nalin Quick Start
# Combines OpenClaw gateway with Nalin AI backend

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  OpenClaw + Nalin Integration" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker Ollama
Write-Host "Checking Docker Ollama..." -ForegroundColor Yellow
$dockerOllama = docker ps | Select-String "ollama"
if ($dockerOllama) {
    Write-Host "OK: Ollama container running" -ForegroundColor Green
} else {
    Write-Host "WARNING: Ollama not running" -ForegroundColor Red
    Write-Host "Start with: docker start ollama" -ForegroundColor Yellow
}
Write-Host ""

# Check Nalin API
Write-Host "Checking Nalin API (port 8002)..." -ForegroundColor Yellow
$nalinPort = netstat -ano | Select-String ":8002.*LISTENING"
if ($nalinPort) {
    Write-Host "OK: Nalin API running" -ForegroundColor Green
    $startNalin = $false
} else {
    Write-Host "Nalin API not running" -ForegroundColor Yellow
    $response = Read-Host "Start Nalin API now? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y' -or $response -eq '') {
        Write-Host "Starting Nalin API..." -ForegroundColor Green
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\..'; python -m aworld.examples.nalin_chatbot.nalin_api_simple" -WindowStyle Minimized
        Start-Sleep -Seconds 5
        Write-Host "Nalin API started" -ForegroundColor Green
        $startNalin = $true
    }
}
Write-Host ""

# Check OpenClaw installation
Write-Host "Checking OpenClaw..." -ForegroundColor Yellow
Set-Location "$PSScriptRoot\openclaw-main"

if (!(Test-Path "node_modules")) {
    Write-Host "OpenClaw dependencies not installed" -ForegroundColor Yellow
    Write-Host "Installing OpenClaw (this may take a few minutes)..." -ForegroundColor Cyan
    npm install
    Write-Host "Installation complete" -ForegroundColor Green
    Write-Host ""
}

# Install Nalin backend dependencies
if (!(Test-Path "node_modules\axios")) {
    Write-Host "Installing Nalin backend dependencies..." -ForegroundColor Cyan
    npm install axios
}

Write-Host "OK: OpenClaw ready" -ForegroundColor Green
Write-Host ""

# Setup selection
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Select Mode" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1 - WhatsApp mode (connect WhatsApp)" -ForegroundColor White
Write-Host "2 - Test mode (CLI only)" -ForegroundColor White
Write-Host "3 - WebChat mode (browser interface)" -ForegroundColor White
Write-Host ""

$mode = Read-Host "Choice (1/2/3)"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Starting OpenClaw Gateway" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

switch ($mode) {
    "1" {
        Write-Host "Starting in WhatsApp mode..." -ForegroundColor Green
        Write-Host ""
        Write-Host "After Gateway starts, run in another terminal:" -ForegroundColor Yellow
        Write-Host "  cd aworld\examples\nalin_chatbot\openclaw-main" -ForegroundColor White
        Write-Host "  npx openclaw channels login" -ForegroundColor White
        Write-Host ""
        npx openclaw gateway --port 18789 --verbose
    }
    "2" {
        Write-Host "Starting in Test mode..." -ForegroundColor Green
        Write-Host ""
        Write-Host "Test the agent:" -ForegroundColor Yellow
        Write-Host "  cd aworld\examples\nalin_chatbot\openclaw-main" -ForegroundColor White
        Write-Host '  npx openclaw agent --message "Hello Nalin!"' -ForegroundColor White
        Write-Host ""
        npx openclaw gateway --port 18789 --verbose
    }
    "3" {
        Write-Host "Starting in WebChat mode..." -ForegroundColor Green
        Write-Host ""
        Write-Host "Access WebChat at:" -ForegroundColor Yellow
        Write-Host "  http://localhost:18789" -ForegroundColor White
        Write-Host ""
        npx openclaw gateway --port 18789 --verbose
    }
    default {
        Write-Host "Starting with default settings..." -ForegroundColor Green
        npx openclaw gateway --port 18789 --verbose
    }
}
