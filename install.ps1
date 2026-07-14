# Ultron Installer for Windows (PowerShell)
# Usage: irm https://raw.githubusercontent.com/.../install.ps1 | iex
# Or: powershell -ExecutionPolicy Bypass -File install.ps1

param(
    [string]$InstallDir = "$HOME\Ultron",
    [string]$PythonVersion = "3.11",
    [switch]$AddToPath = $true
)

$ErrorActionPreference = "Stop"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  Ultron Installer for Windows" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonCmd = Get-Command python -ErrorAction Stop
    $pythonVersion = & python --version 2>&1
    Write-Host "  Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Python not found. Please install Python 3.11+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Create install directory
Write-Host "[2/5] Creating install directory: $InstallDir" -ForegroundColor Yellow
if (!(Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir | Out-Null
    Write-Host "  Created directory" -ForegroundColor Green
} else {
    Write-Host "  Directory exists" -ForegroundColor Green
}

# Clone or update repository
Write-Host "[3/5] Installing Ultron..." -ForegroundColor Yellow
Set-Location $InstallDir

if (Test-Path ".git") {
    Write-Host "  Updating existing installation..." -ForegroundColor Yellow
    git pull --quiet
} else {
    Write-Host "  Cloning repository..." -ForegroundColor Yellow
    if (git clone https://github.com/Lucas-Grid/Ultron.git . --quiet 2>$null) {
        Write-Host "  Cloned from https://github.com/Lucas-Grid/Ultron" -ForegroundColor Green
    } else {
        Write-Host "  NOTE: Git clone failed (not a git repo?). Continuing with local files..." -ForegroundColor Yellow
    }
}

# Create virtual environment
Write-Host "[4/5] Setting up virtual environment..." -ForegroundColor Yellow
if (!(Test-Path "venv")) {
    python -m venv venv
    Write-Host "  Created venv" -ForegroundColor Green
} else {
    Write-Host "  Venv exists" -ForegroundColor Green
}

# Activate and install dependencies
Write-Host "  Installing dependencies..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip install -e ".[dev]" --quiet --upgrade pip

# Create .env template
if (!(Test-Path ".ultron\.env")) {
    New-Item -ItemType Directory -Path ".ultron" -Force | Out-Null
    @"
# Ultron Configuration
NVIDIA_API_KEY=your_api_key_here
# ANTHROPIC_API_KEY=
# OPENAI_API_KEY=
"@ | Out-File -FilePath ".ultron\.env" -Encoding utf8
    Write-Host "  Created .ultron\.env template - EDIT THIS FILE WITH YOUR API KEYS" -ForegroundColor Yellow
}

# Add to PATH (optional)
if ($AddToPath) {
    Write-Host "[5/5] Adding Ultron to PATH..." -ForegroundColor Yellow
    $ultronPath = "$InstallDir\venv\Scripts"
    $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($currentPath -notlike "*$ultronPath*") {
        [Environment]::SetEnvironmentVariable("Path", "$currentPath;$ultronPath", "User")
        Write-Host "  Added to user PATH" -ForegroundColor Green
        Write-Host "  NOTE: Restart your terminal for PATH changes to take effect" -ForegroundColor Yellow
    } else {
        Write-Host "  Already in PATH" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "  Ultron installed successfully!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Edit .ultron\.env with your API keys" -ForegroundColor White
Write-Host "  2. Run: ultron doctor" -ForegroundColor White
Write-Host "  3. Run: ultron run 'your task'" -ForegroundColor White
Write-Host ""
Write-Host "Docs: https://github.com/user/Ultron/blob/main/README.md" -ForegroundColor Cyan