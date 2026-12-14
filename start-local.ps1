$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$frontend = Join-Path $root "frontend"
$python = Join-Path $root "backend\.venv\Scripts\uvicorn.exe"
$alembic = Join-Path $root "backend\.venv\Scripts\alembic.exe"
$node = (Get-Command node.exe -ErrorAction Stop).Source
$vite = Join-Path $frontend "node_modules\vite\bin\vite.js"

if (-not (Test-Path $python)) {
    throw "Backend environment not found. Create backend\.venv and install the backend dependencies first."
}
if (-not (Test-Path $alembic)) {
    throw "Backend migration tool not found. Install the backend dependencies first."
}
if (-not (Test-Path $vite)) {
    throw "Frontend dependencies not found. Run 'npm ci' from the frontend directory first."
}

foreach ($port in @(8010, 5173)) {
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $port)
    try {
        $listener.Start()
        $listener.Stop()
    }
    catch {
        throw "Port $port is already in use. Close the process using it, then run this script again."
    }
}

& $alembic -c (Join-Path $root "backend\alembic.ini") upgrade head
if ($LASTEXITCODE -ne 0) {
    throw "Database migration failed. Review the migration output before starting the API."
}

Start-Process -FilePath $python `
    -ArgumentList @("app.api.main:app", "--app-dir", "backend", "--host", "127.0.0.1", "--port", "8010") `
    -WorkingDirectory $root

Start-Process -FilePath $node `
    -ArgumentList @($vite, "--host", "127.0.0.1", "--port", "5173", "--strictPort") `
    -WorkingDirectory $frontend

$apiReady = $false
$siteReady = $false
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    try {
        $null = Invoke-WebRequest -Uri "http://127.0.0.1:8010/healthz" -TimeoutSec 2
        $apiReady = $true
    }
    catch { }

    try {
        $null = Invoke-WebRequest -Uri "http://127.0.0.1:5173/" -TimeoutSec 2
        $siteReady = $true
    }
    catch { }

    if ($apiReady -and $siteReady) { break }
    Start-Sleep -Seconds 1
}

if (-not $apiReady -or -not $siteReady) {
    throw "A local service did not become ready. Check the backend and frontend console windows for errors."
}

Write-Host "Backend ready: http://127.0.0.1:8010/docs"
Write-Host "Waypoint ready: http://127.0.0.1:5173"
Start-Process "http://127.0.0.1:5173"
