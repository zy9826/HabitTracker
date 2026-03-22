param(
    [ValidateSet("start", "stop", "status")]
    [string]$Action = "start"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendPath = Join-Path $ProjectRoot "backend"
$FrontendPath = Join-Path $ProjectRoot "frontend"
$BackendPython = Join-Path $BackendPath ".venv\Scripts\python.exe"
$BackendEnv = Join-Path $BackendPath ".env"
$BackendEnvExample = Join-Path $BackendPath ".env.example"
$FrontendNodeModules = Join-Path $FrontendPath "node_modules"
$BackendOutLog = Join-Path $BackendPath "backend-dev.out.log"
$BackendErrLog = Join-Path $BackendPath "backend-dev.err.log"
$FrontendOutLog = Join-Path $FrontendPath "frontend-dev.out.log"
$FrontendErrLog = Join-Path $FrontendPath "frontend-dev.err.log"
$BackendPort = 8000
$FrontendPort = 5173

function Get-PortProcessId {
    param([int]$Port)

    $connection = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($null -eq $connection) {
        return $null
    }
    return $connection.OwningProcess
}

function Test-HttpReady {
    param(
        [string]$Url,
        [int]$TimeoutSeconds = 30
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $response = Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 5
            if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                return $true
            }
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    return $false
}

function Ensure-BackendEnv {
    if (Test-Path $BackendEnv) {
        return
    }

    if (Test-Path $BackendEnvExample) {
        Copy-Item $BackendEnvExample $BackendEnv
        (Get-Content $BackendEnv) `
            -replace "JWT_SECRET_KEY=replace-with-a-strong-secret", "JWT_SECRET_KEY=local-dev-secret-key" |
            Set-Content $BackendEnv
        return
    }

    @"
APP_NAME=Habit Tracker API
APP_ENV=local
APP_HOST=0.0.0.0
APP_PORT=8000
API_V1_PREFIX=/api/v1
DATABASE_URL=sqlite:///./habit_tracker.db

POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
POSTGRES_DB=habit_tracker
POSTGRES_USER=habit_user
POSTGRES_PASSWORD=change_me

JWT_SECRET_KEY=local-dev-secret-key
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ALLOW_ORIGINS=["http://localhost:5173"]
"@ | Set-Content $BackendEnv
}

function Assert-Prerequisites {
    if (-not (Test-Path $BackendPython)) {
        throw ("Backend venv not found: {0}" -f $BackendPython)
    }

    if (-not (Test-Path $FrontendNodeModules)) {
        throw ("Frontend node_modules not found: {0}. Run `pnpm install` in frontend first." -f $FrontendNodeModules)
    }
}

function Start-Backend {
    $backendProcessId = Get-PortProcessId -Port $BackendPort
    if ($backendProcessId) {
        Write-Host ("Backend already running. PID: {0}, Port: {1}" -f $backendProcessId, $BackendPort)
        return $backendProcessId
    }

    if (Test-Path $BackendOutLog) { Remove-Item $BackendOutLog }
    if (Test-Path $BackendErrLog) { Remove-Item $BackendErrLog }

    $process = Start-Process `
        -FilePath $BackendPython `
        -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "$BackendPort" `
        -WorkingDirectory $BackendPath `
        -RedirectStandardOutput $BackendOutLog `
        -RedirectStandardError $BackendErrLog `
        -PassThru

    if (-not (Test-HttpReady -Url "http://127.0.0.1:$BackendPort/api/v1/health")) {
        $errorLog = ""
        if (Test-Path $BackendErrLog) {
            $errorLog = Get-Content $BackendErrLog -Tail 50 | Out-String
        }
        throw ("Backend failed to start.`n{0}" -f $errorLog)
    }

    Write-Host ("Backend started. PID: {0}" -f $process.Id)
    return $process.Id
}

function Start-Frontend {
    $frontendProcessId = Get-PortProcessId -Port $FrontendPort
    if ($frontendProcessId) {
        Write-Host ("Frontend already running. PID: {0}, Port: {1}" -f $frontendProcessId, $FrontendPort)
        return $frontendProcessId
    }

    if (Test-Path $FrontendOutLog) { Remove-Item $FrontendOutLog }
    if (Test-Path $FrontendErrLog) { Remove-Item $FrontendErrLog }

    $process = Start-Process `
        -FilePath "pnpm.cmd" `
        -ArgumentList "dev", "--host", "0.0.0.0", "--port", "$FrontendPort" `
        -WorkingDirectory $FrontendPath `
        -RedirectStandardOutput $FrontendOutLog `
        -RedirectStandardError $FrontendErrLog `
        -PassThru

    if (-not (Test-HttpReady -Url "http://127.0.0.1:$FrontendPort")) {
        $errorLog = ""
        if (Test-Path $FrontendErrLog) {
            $errorLog = Get-Content $FrontendErrLog -Tail 50 | Out-String
        }
        throw ("Frontend failed to start.`n{0}" -f $errorLog)
    }

    Write-Host ("Frontend started. PID: {0}" -f $process.Id)
    return $process.Id
}

function Stop-ServiceByPort {
    param([int]$Port)

    $processId = Get-PortProcessId -Port $Port
    if (-not $processId) {
        Write-Host ("No service running on port {0}" -f $Port)
        return
    }

    Stop-Process -Id $processId -Force
    Write-Host ("Stopped service on port {0}. PID: {1}" -f $Port, $processId)
}

function Show-Status {
    $backendProcessId = Get-PortProcessId -Port $BackendPort
    $frontendProcessId = Get-PortProcessId -Port $FrontendPort

    if ($frontendProcessId) {
        Write-Host ("Frontend: running, PID {0}, http://localhost:{1}" -f $frontendProcessId, $FrontendPort)
    } else {
        Write-Host "Frontend: stopped"
    }

    if ($backendProcessId) {
        Write-Host ("Backend: running, PID {0}, http://127.0.0.1:{1}" -f $backendProcessId, $BackendPort)
    } else {
        Write-Host "Backend: stopped"
    }
}

switch ($Action) {
    "start" {
        Assert-Prerequisites
        Ensure-BackendEnv

        $backendProcessId = Start-Backend
        $frontendProcessId = Start-Frontend

        Write-Host ""
        Write-Host "Ready."
        Write-Host ("Frontend: http://localhost:{0}" -f $FrontendPort)
        Write-Host ("Backend:  http://127.0.0.1:{0}" -f $BackendPort)
        Write-Host ("Docs:     http://127.0.0.1:{0}/docs" -f $BackendPort)
        Write-Host ("Frontend PID: {0}" -f $frontendProcessId)
        Write-Host ("Backend PID:  {0}" -f $backendProcessId)
        Write-Host ""
        Write-Host "Logs:"
        Write-Host ("  {0}" -f $BackendOutLog)
        Write-Host ("  {0}" -f $BackendErrLog)
        Write-Host ("  {0}" -f $FrontendOutLog)
        Write-Host ("  {0}" -f $FrontendErrLog)

        Start-Process ("http://localhost:{0}" -f $FrontendPort)
    }
    "stop" {
        Stop-ServiceByPort -Port $FrontendPort
        Stop-ServiceByPort -Port $BackendPort
    }
    "status" {
        Show-Status
    }
}
