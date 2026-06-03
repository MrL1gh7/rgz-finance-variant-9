param(
    [switch]$SkipDocker
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $Root

Write-Host "== RGZ Finance Variant 9 local start ==" -ForegroundColor Cyan

if (!(Test-Path -LiteralPath ".env")) {
    Copy-Item -LiteralPath ".env.example" -Destination ".env"
    Write-Host "Created .env from .env.example"
}

$VenvPython = Join-Path $Root ".venv\Scripts\python.exe"
if (!(Test-Path -LiteralPath $VenvPython)) {
    $PythonLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($PythonLauncher) {
        & py -3 -m venv .venv
    }
    else {
        & python -m venv .venv
    }
}

& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r requirements.txt

if (!$SkipDocker) {
    $Docker = Get-Command docker -ErrorAction SilentlyContinue
    if (!$Docker) {
        throw "Docker was not found. Install Docker Desktop or run .\run_local.ps1 -SkipDocker if PostgreSQL is already available."
    }

    docker compose up -d db

    Write-Host "Waiting for PostgreSQL..." -ForegroundColor Cyan
    for ($i = 0; $i -lt 30; $i++) {
        docker compose exec -T db pg_isready -U finance_user -d finance_db *> $null
        if ($LASTEXITCODE -eq 0) {
            break
        }
        Start-Sleep -Seconds 2
    }
}

& $VenvPython -m finance_app.init_db

$EscapedRoot = $Root.Replace("'", "''")
$EscapedPython = $VenvPython.Replace("'", "''")

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-Command", "Set-Location -LiteralPath '$EscapedRoot'; & '$EscapedPython' -m finance_app.rate_service"
)

Start-Sleep -Seconds 2

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-Command", "Set-Location -LiteralPath '$EscapedRoot'; & '$EscapedPython' -m finance_app.app"
)

Write-Host ""
Write-Host "Application:      http://127.0.0.1:5000" -ForegroundColor Green
Write-Host "Rate service:     http://127.0.0.1:5001/rate?currency=USD" -ForegroundColor Green
Write-Host "Stop servers by closing the two opened PowerShell windows." -ForegroundColor Yellow
