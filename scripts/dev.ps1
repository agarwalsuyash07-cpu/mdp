# AquaLens Development Launcher (Windows PowerShell)
$ErrorActionPreference = "Stop"

$Root     = Split-Path $PSScriptRoot -Parent
$Backend  = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"
$Venv     = Join-Path $Backend ".venv"
$Pip      = Join-Path $Venv "Scripts\pip.exe"
$Python   = Join-Path $Venv "Scripts\python.exe"
$Cmd      = $env:ComSpec

Write-Host "==> AquaLens Development Environment" -ForegroundColor Cyan
Write-Host ""

# ---------- Python venv ----------
if (-not (Test-Path $Venv)) {
    Write-Host "==> Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv $Venv
}

Write-Host "==> Installing Python dependencies (prefer prebuilt wheels)..." -ForegroundColor Yellow
& $Pip install --prefer-binary -q -r (Join-Path $Backend "requirements.txt")

# ---------- ML models ----------
$Classifier = Join-Path $Backend "app\ml\models\classifier.pkl"
if (-not (Test-Path $Classifier)) {
    Write-Host "==> Training ML models (first run, about 60 seconds)..." -ForegroundColor Yellow
    Push-Location $Backend
    & $Python "scripts\train_models.py"
    Pop-Location
}

# ---------- Node modules ----------
$NodeModules = Join-Path $Frontend "node_modules"
if (-not (Test-Path $NodeModules)) {
    Write-Host "==> Installing frontend dependencies..." -ForegroundColor Yellow
    Push-Location $Frontend
    & $Cmd /c "npm install"
    Pop-Location
}

Write-Host ""
Write-Host "==> Backend  : http://localhost:8000" -ForegroundColor Green
Write-Host "==> Frontend : http://localhost:5173" -ForegroundColor Green
Write-Host "==> API docs : http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop both servers." -ForegroundColor DarkGray
Write-Host ""

# ---------- Launch backend ----------
# Use "python -m uvicorn" — avoids depending on uvicorn.exe existing as a separate file
$BackendProc = Start-Process -FilePath $Python `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--reload", "--port", "8000" `
    -WorkingDirectory $Backend `
    -PassThru `
    -NoNewWindow

# ---------- Launch frontend ----------
# npm is npm.cmd on Windows — must go through cmd.exe
$FrontendProc = Start-Process -FilePath $Cmd `
    -ArgumentList "/c", "npm run dev" `
    -WorkingDirectory $Frontend `
    -PassThru `
    -NoNewWindow

Write-Host "Backend  PID: $($BackendProc.Id)" -ForegroundColor DarkCyan
Write-Host "Frontend PID: $($FrontendProc.Id)" -ForegroundColor DarkGreen
Write-Host ""

try {
    while (-not $BackendProc.HasExited -and -not $FrontendProc.HasExited) {
        Start-Sleep -Seconds 1
    }
} finally {
    Write-Host "Stopping servers..." -ForegroundColor Yellow
    if (-not $BackendProc.HasExited)  { Stop-Process -Id $BackendProc.Id  -Force -ErrorAction SilentlyContinue }
    if (-not $FrontendProc.HasExited) { Stop-Process -Id $FrontendProc.Id -Force -ErrorAction SilentlyContinue }
}
