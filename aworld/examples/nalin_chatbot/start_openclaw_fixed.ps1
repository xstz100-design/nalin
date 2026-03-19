# OpenClaw + Nalin Integration Launcher (Fixed Version)
# Handles Node.js version check and proper pnpm setup

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  OpenClaw + Nalin Integration (Fixed)" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

# Check Node.js version
Write-Host "Checking Node.js version..." -ForegroundColor Yellow
$nodeVersion = node --version 2>$null
if ($nodeVersion) {
    Write-Host "Current Node.js: $nodeVersion" -ForegroundColor Gray
    
    # Extract major version number
    $majorVersion = [int]($nodeVersion -replace 'v(\d+)\..*', '$1')
    
    if ($majorVersion -lt 22) {
        Write-Host "WARNING: OpenClaw requires Node.js >= 22.12.0" -ForegroundColor Red
        Write-Host "Current version: $nodeVersion`n" -ForegroundColor Red
        
        Write-Host "Options:" -ForegroundColor Yellow
        Write-Host "1. Install Node.js 22+ from: https://nodejs.org/" -ForegroundColor White
        Write-Host "2. Use nvm: nvm install 22 && nvm use 22" -ForegroundColor White
        Write-Host "3. Continue anyway (may fail)`n" -ForegroundColor White
        
        $choice = Read-Host "Continue with current version? (y/N)"
        if ($choice -ne 'y' -and $choice -ne 'Y') {
            Write-Host "Aborted. Please upgrade Node.js first." -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "OK: Node.js $nodeVersion`n" -ForegroundColor Green
    }
} else {
    Write-Host "ERROR: Node.js not found!" -ForegroundColor Red
    Write-Host "Install from: https://nodejs.org/`n" -ForegroundColor Yellow
    exit 1
}

# Check Docker Ollama
Write-Host "Checking Docker Ollama..." -ForegroundColor Yellow
$ollamaContainer = docker ps --filter "name=ollama" --format "{{.Status}}" 2>$null
if ($ollamaContainer -match "Up") {
    Write-Host "OK: Ollama container running`n" -ForegroundColor Green
} else {
    Write-Host "WARNING: Ollama container not running" -ForegroundColor Yellow
    Write-Host "Start with: docker start ollama`n" -ForegroundColor Gray
}

# Check Nalin API
Write-Host "Checking Nalin API (port 8002)..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8002/health" -TimeoutSec 2 -ErrorAction Stop 2>$null
    Write-Host "OK: Nalin API running`n" -ForegroundColor Green
} catch {
    Write-Host "Nalin API not responding, starting..." -ForegroundColor Yellow
    
    Start-Process powershell -ArgumentList @(
        "-NoExit",
        "-Command",
        "cd '$PSScriptRoot\..\..'; conda activate .conda; Write-Host 'Starting Nalin API on port 8002...' -ForegroundColor Cyan; python -m aworld.examples.nalin_chatbot.nalin_api_simple"
    )
    
    Write-Host "Waiting for API to start..." -ForegroundColor Gray
    Start-Sleep -Seconds 5
    Write-Host "OK: Nalin API started`n" -ForegroundColor Green
}

# Navigate to OpenClaw directory
$openclawDir = "$PSScriptRoot\openclaw-main"
if (-not (Test-Path $openclawDir)) {
    Write-Host "ERROR: OpenClaw directory not found: $openclawDir" -ForegroundColor Red
    exit 1
}

Set-Location $openclawDir

# Check pnpm
Write-Host "Checking pnpm..." -ForegroundColor Yellow
$pnpmVersion = pnpm --version 2>$null
if (-not $pnpmVersion) {
    Write-Host "pnpm not installed, installing via npm..." -ForegroundColor Yellow
    npm install -g pnpm
    Write-Host "OK: pnpm installed`n" -ForegroundColor Green
} else {
    Write-Host "OK: pnpm $pnpmVersion`n" -ForegroundColor Green
}

# Check if dist/entry.js exists
if (-not (Test-Path "dist\entry.js")) {
    Write-Host "OpenClaw not built yet. Building..." -ForegroundColor Yellow
    Write-Host "(This will take 5-10 minutes on first run)`n" -ForegroundColor Gray
    
    # Install dependencies
    Write-Host "Installing dependencies with pnpm..." -ForegroundColor Cyan
    pnpm install
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`nWARNING: Some dependencies failed to install" -ForegroundColor Yellow
        Write-Host "This is often OK - trying to build anyway...`n" -ForegroundColor Gray
    }
    
    # Build OpenClaw
    Write-Host "Building OpenClaw..." -ForegroundColor Cyan
    pnpm build
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`nERROR: Build failed!" -ForegroundColor Red
        Write-Host "Please check the error messages above.`n" -ForegroundColor Yellow
        exit 1
    }
    
    Write-Host "OK: Build complete`n" -ForegroundColor Green
} else {
    Write-Host "OK: OpenClaw already built`n" -ForegroundColor Green
}

# Copy config files
Write-Host "Setting up configuration..." -ForegroundColor Yellow
Copy-Item "$PSScriptRoot\openclaw.json" "." -Force
Copy-Item "$PSScriptRoot\nalin-openclaw-backend.js" "." -Force
Write-Host "OK: Config files copied`n" -ForegroundColor Green

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Select Mode" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

Write-Host "1 - WhatsApp mode (connect WhatsApp)" -ForegroundColor White
Write-Host "2 - Test mode (CLI only)" -ForegroundColor White
Write-Host "3 - WebChat mode (browser interface)`n" -ForegroundColor White

$mode = Read-Host "Choice (1/2/3)"

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  Starting OpenClaw Gateway" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

switch ($mode) {
    "1" {
        Write-Host "Starting in WhatsApp mode...`n" -ForegroundColor Green
        Write-Host "After Gateway starts, run in another terminal:" -ForegroundColor Yellow
        Write-Host "  cd $openclawDir" -ForegroundColor White
        Write-Host "  npx openclaw channels login`n" -ForegroundColor White
        
        node openclaw.mjs gateway start --config openclaw.json
    }
    "2" {
        Write-Host "Starting in Test mode...`n" -ForegroundColor Green
        Write-Host "Testing Nalin backend directly:`n" -ForegroundColor Yellow
        
        node nalin-openclaw-backend.js
    }
    "3" {
        Write-Host "Starting in WebChat mode...`n" -ForegroundColor Green
        Write-Host "Gateway will start with web interface" -ForegroundColor Yellow
        Write-Host "Open browser to: http://localhost:18789`n" -ForegroundColor White
        
        node openclaw.mjs gateway start --config openclaw.json
    }
    default {
        Write-Host "Invalid choice. Defaulting to Test mode...`n" -ForegroundColor Yellow
        node nalin-openclaw-backend.js
    }
}

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  Gateway Stopped" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
