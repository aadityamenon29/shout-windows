# Shout for Windows — Setup Script
# Run: powershell -ExecutionPolicy Bypass -File setup.ps1

$ErrorActionPreference = "Stop"

$ModelDir = "$env:LOCALAPPDATA\shout\models"
$ModelFile = "$ModelDir\ggml-small.en.bin"
$ModelUrl = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.en.bin"

# 1. Check Python
Write-Host "Checking Python..." -ForegroundColor Cyan
try {
    $pyVersion = python --version 2>&1
    Write-Host "  Found: $pyVersion"
} catch {
    Write-Host "  ERROR: Python not found. Install Python 3.11+ from https://python.org" -ForegroundColor Red
    exit 1
}

# 2. Check/install uv
Write-Host "Checking uv..." -ForegroundColor Cyan
try {
    $uvVersion = uv --version 2>&1
    Write-Host "  Found: $uvVersion"
} catch {
    Write-Host "  Installing uv..." -ForegroundColor Yellow
    irm https://astral.sh/uv/install.ps1 | iex
}

# 3. Download Whisper model
Write-Host "Checking Whisper model..." -ForegroundColor Cyan
if (Test-Path $ModelFile) {
    Write-Host "  Model already downloaded."
} else {
    Write-Host "  Downloading ggml-small.en model (~466MB)..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $ModelDir -Force | Out-Null
    Invoke-WebRequest -Uri $ModelUrl -OutFile $ModelFile
    Write-Host "  Done."
}

# 4. Install Python dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
uv sync

Write-Host ""
Write-Host "Setup complete! Run: uv run python main.py" -ForegroundColor Green
Write-Host "Or use: .\run.bat" -ForegroundColor Green
