# Ultron Installer for Windows (PowerShell)
# Usage: irm https://raw.githubusercontent.com/Lucas-Grid/Ultron/main/install.ps1 | iex
# Or: powershell -ExecutionPolicy Bypass -File install.ps1

param(
    [string]$InstallDir = "$HOME\Ultron",
    [string]$RepoUrl = "https://github.com/Lucas-Grid/Ultron.git",
    [switch]$AddToPath = $true
)

$ErrorActionPreference = "Stop"

function Write-Step($n, $msg) { Write-Host "[$n] $msg" -ForegroundColor Yellow }
function Write-OK($msg)       { Write-Host "  $msg" -ForegroundColor Green }
function Write-Warn($msg)     { Write-Host "  $msg" -ForegroundColor Yellow }
function Write-Err($msg)      { Write-Host "  ERROR: $msg" -ForegroundColor Red }

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  Ultron Installer for Windows" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Python
Write-Step "1/5" "Checking Python installation..."
try {
    $pythonCmd = Get-Command python -ErrorAction Stop
    $pv = & python --version 2>&1
    Write-OK "Found: $pv"
} catch {
    Write-Err "Python not found. Install Python 3.11+ from https://python.org"
    exit 1
}

# 2. Create install directory
Write-Step "2/5" "Preparing install directory: $InstallDir"
if (!(Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir | Out-Null
    Write-OK "Created directory"
} else {
    Write-OK "Directory exists"
}

# 3. Get source code (clone or repair existing git repo)
Write-Step "3/5" "Installing Ultron source..."
Set-Location $InstallDir

$haveRepo = $false
if (Test-Path ".git") {
    # Existing .git — make sure remote is correct, then pull
    try {
        $remote = git remote get-url origin 2>$null
        if ($remote -ne $RepoUrl) {
            git remote set-url origin $RepoUrl
        }
        git pull --quiet 2>$null
        if ($LASTEXITCODE -eq 0) {
            $haveRepo = $true
            Write-OK "Updated existing repository"
        }
    } catch { }
}

if (-not $haveRepo) {
    # Try cloning into a temp subdir then move contents in (avoids "clone into non-empty dir" issues)
    $tmp = Join-Path $InstallDir ".ultron_clone_tmp"
    if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
    if (git clone $RepoUrl $tmp --quiet 2>$null) {
        # Move everything (including .git) into InstallDir
        Get-ChildItem -Path $tmp -Force | ForEach-Object {
            Move-Item -Path $_.FullName -Destination $InstallDir -Force
        }
        Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
        $haveRepo = $true
        Write-OK "Cloned from $RepoUrl"
    } else {
        Write-Warn "Git clone failed. Checking for existing source files..."
        $haveRepo = (Test-Path "pyproject.toml")
        if (-not $haveRepo) {
            Write-Err "No source code available and git clone failed. Check your network/proxy and retry."
            exit 1
        }
    }
}

# 4. Virtual environment + dependencies
Write-Step "4/5" "Setting up virtual environment..."
if (!(Test-Path "venv")) {
    python -m venv venv
    Write-OK "Created venv"
} else {
    Write-OK "Venv exists"
}

# Activate and install
. .\venv\Scripts\Activate.ps1
Write-Host "  Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet 2>$null
Write-Host "  Installing dependencies (this may take a few minutes)..." -ForegroundColor Yellow
pip install -e ".[dev]"
if ($LASTEXITCODE -ne 0) {
    Write-Err "Dependency installation failed. See output above."
    exit 1
}
Write-OK "Dependencies installed"

# Create .env template
if (!(Test-Path ".ultron\.env")) {
    New-Item -ItemType Directory -Path ".ultron" -Force | Out-Null
    @"
# Ultron Configuration
NVIDIA_API_KEY=your_api_key_here
# ANTHROPIC_API_KEY=
# OPENAI_API_KEY=
"@ | Out-File -FilePath ".ultron\.env" -Encoding utf8
    Write-Warn "Created .ultron\.env template - EDIT THIS FILE WITH YOUR API KEYS"
}

# 5. PATH
if ($AddToPath) {
    Write-Step "5/5" "Adding Ultron to PATH..."
    $ultronPath = "$InstallDir\venv\Scripts"
    $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($currentPath -notlike "*$ultronPath*") {
        [Environment]::SetEnvironmentVariable("Path", "$currentPath;$ultronPath", "User")
        Write-OK "Added to user PATH"
        Write-Warn "Restart your terminal for PATH changes to take effect"
    } else {
        Write-OK "Already in PATH"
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
Write-Host "Docs: https://github.com/Lucas-Grid/Ultron/blob/main/README.md" -ForegroundColor Cyan
