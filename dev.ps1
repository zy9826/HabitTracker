param(
    [ValidateSet("start", "stop", "status")]
    [string]$Action = "start",
    [switch]$NoBrowser
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendPath = Join-Path $ProjectRoot "backend"
$FrontendPath = Join-Path $ProjectRoot "frontend"
$BackendPython = Join-Path $BackendPath ".venv\Scripts\python.exe"
$BackendAlembicIni = Join-Path $BackendPath "alembic.ini"
$BackendEnv = Join-Path $BackendPath ".env"
$BackendEnvExample = Join-Path $BackendPath ".env.example"
$FrontendNodeModules = Join-Path $FrontendPath "node_modules"
$BackendOutLog = Join-Path $BackendPath "backend-dev.out.log"
$BackendErrLog = Join-Path $BackendPath "backend-dev.err.log"
$FrontendOutLog = Join-Path $FrontendPath "frontend-dev.out.log"
$FrontendErrLog = Join-Path $FrontendPath "frontend-dev.err.log"
$BackendPidFile = Join-Path $BackendPath ".backend-dev.pid"
$FrontendPidFile = Join-Path $FrontendPath ".frontend-dev.pid"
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

function Get-PidFromFile {
    param([string]$PidFile)

    if (-not (Test-Path $PidFile)) {
        return $null
    }

    $raw = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
    if (-not $raw) {
        return $null
    }

    $parsedPid = 0
    if ([int]::TryParse($raw, [ref]$parsedPid)) {
        return $parsedPid
    }
    return $null
}

function Set-PidFile {
    param(
        [string]$PidFile,
        [int]$ProcessId
    )

    "$ProcessId" | Set-Content $PidFile
}

function Clear-PidFile {
    param([string]$PidFile)

    if (Test-Path $PidFile) {
        Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    }
}

function Stop-ProcessIfRunning {
    param([int]$ProcessId)

    $process = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
    if ($null -eq $process) {
        return $false
    }

    Stop-Process -Id $ProcessId -Force -ErrorAction Stop
    return $true
}

function Stop-ResidualProcess {
    param(
        [string]$PidFile,
        [int]$Port,
        [string]$Name
    )

    $portProcessId = Get-PortProcessId -Port $Port
    if ($portProcessId) {
        Stop-ProcessIfRunning -ProcessId $portProcessId | Out-Null
        Write-Host ("Stopped {0} process on port {1}. PID: {2}" -f $Name, $Port, $portProcessId)
        Clear-PidFile -PidFile $PidFile
        return
    }

    $pidFromFile = Get-PidFromFile -PidFile $PidFile
    if ($pidFromFile -and (Stop-ProcessIfRunning -ProcessId $pidFromFile)) {
        Write-Host ("Stopped residual {0} process from pid file. PID: {1}" -f $Name, $pidFromFile)
    }
    Clear-PidFile -PidFile $PidFile
}

function Reset-LogFile {
    param([string]$Path)

    try {
        if (Test-Path $Path) {
            Remove-Item $Path -Force -ErrorAction Stop
        }
    } catch {
        $archivePath = "{0}.{1}.bak" -f $Path, (Get-Date -Format "yyyyMMddHHmmss")
        try {
            Move-Item $Path $archivePath -Force -ErrorAction Stop
        } catch {
            Write-Host ("Could not rotate log file {0}; keeping existing file." -f $Path)
        }
    }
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

    if (-not (Test-Path $BackendAlembicIni)) {
        throw ("Backend Alembic config not found: {0}" -f $BackendAlembicIni)
    }

    if (-not (Test-Path $FrontendNodeModules)) {
        throw ("Frontend node_modules not found: {0}. Run `pnpm install` in frontend first." -f $FrontendNodeModules)
    }
}

function Invoke-BackendMigrations {
    Push-Location $BackendPath
    try {
        $migrationOutFile = Join-Path $BackendPath ".alembic-upgrade.out.log"
        $migrationErrFile = Join-Path $BackendPath ".alembic-upgrade.err.log"

        Remove-Item $migrationOutFile -Force -ErrorAction SilentlyContinue
        Remove-Item $migrationErrFile -Force -ErrorAction SilentlyContinue

        $migrationProcess = Start-Process `
            -FilePath $BackendPython `
            -ArgumentList "-m", "alembic", "upgrade", "head" `
            -WorkingDirectory $BackendPath `
            -RedirectStandardOutput $migrationOutFile `
            -RedirectStandardError $migrationErrFile `
            -PassThru `
            -Wait

        if ($migrationProcess.ExitCode -ne 0) {
            $outputParts = @()
            if (Test-Path $migrationOutFile) {
                $outputParts += Get-Content $migrationOutFile -Raw
            }
            if (Test-Path $migrationErrFile) {
                $outputParts += Get-Content $migrationErrFile -Raw
            }
            $message = if ($outputParts.Count -gt 0) { ($outputParts -join "`n").Trim() } else { "Unknown migration error." }
            throw ("Backend migrations failed.`n{0}" -f $message)
        }
        Write-Host "Backend migrations applied."
    } finally {
        Pop-Location
    }
}

function Start-Backend {
    $backendProcessId = Get-PortProcessId -Port $BackendPort
    if ($backendProcessId) {
        Write-Host ("Backend already running. PID: {0}, Port: {1}" -f $backendProcessId, $BackendPort)
        Set-PidFile -PidFile $BackendPidFile -ProcessId $backendProcessId
        return $backendProcessId
    }

    Stop-ResidualProcess -PidFile $BackendPidFile -Port $BackendPort -Name "backend"
    Reset-LogFile -Path $BackendOutLog
    Reset-LogFile -Path $BackendErrLog

    $process = Start-Process `
        -FilePath $BackendPython `
        -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "$BackendPort" `
        -WorkingDirectory $BackendPath `
        -RedirectStandardOutput $BackendOutLog `
        -RedirectStandardError $BackendErrLog `
        -PassThru

    Set-PidFile -PidFile $BackendPidFile -ProcessId $process.Id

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
        Set-PidFile -PidFile $FrontendPidFile -ProcessId $frontendProcessId
        return $frontendProcessId
    }

    Stop-ResidualProcess -PidFile $FrontendPidFile -Port $FrontendPort -Name "frontend"
    Reset-LogFile -Path $FrontendOutLog
    Reset-LogFile -Path $FrontendErrLog

    $process = Start-Process `
        -FilePath "pnpm.cmd" `
        -ArgumentList "dev", "--host", "0.0.0.0", "--port", "$FrontendPort" `
        -WorkingDirectory $FrontendPath `
        -RedirectStandardOutput $FrontendOutLog `
        -RedirectStandardError $FrontendErrLog `
        -PassThru

    Set-PidFile -PidFile $FrontendPidFile -ProcessId $process.Id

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
    param(
        [int]$Port,
        [string]$PidFile,
        [string]$Name
    )

    $processId = Get-PortProcessId -Port $Port
    if ($processId) {
        Stop-Process -Id $processId -Force
        Write-Host ("Stopped {0} service on port {1}. PID: {2}" -f $Name, $Port, $processId)
        Clear-PidFile -PidFile $PidFile
        return
    }

    $pidFromFile = Get-PidFromFile -PidFile $PidFile
    if ($pidFromFile -and (Stop-ProcessIfRunning -ProcessId $pidFromFile)) {
        Write-Host ("Stopped residual {0} service from pid file. PID: {1}" -f $Name, $pidFromFile)
        Clear-PidFile -PidFile $PidFile
        return
    }

    Write-Host ("No service running for {0}" -f $Name)
    Clear-PidFile -PidFile $PidFile
}

function Show-Status {
    $backendProcessId = Get-PortProcessId -Port $BackendPort
    $frontendProcessId = Get-PortProcessId -Port $FrontendPort
    $backendPidFromFile = Get-PidFromFile -PidFile $BackendPidFile
    $frontendPidFromFile = Get-PidFromFile -PidFile $FrontendPidFile

    if ($backendPidFromFile -and -not (Get-Process -Id $backendPidFromFile -ErrorAction SilentlyContinue)) {
        Clear-PidFile -PidFile $BackendPidFile
        $backendPidFromFile = $null
    }

    if ($frontendPidFromFile -and -not (Get-Process -Id $frontendPidFromFile -ErrorAction SilentlyContinue)) {
        Clear-PidFile -PidFile $FrontendPidFile
        $frontendPidFromFile = $null
    }

    if ($frontendProcessId) {
        Write-Host ("Frontend: running, PID {0}, http://localhost:{1}" -f $frontendProcessId, $FrontendPort)
    } elseif ($frontendPidFromFile) {
        Write-Host ("Frontend: residual process tracked by pid file, PID {0}" -f $frontendPidFromFile)
    } else {
        Write-Host "Frontend: stopped"
    }

    if ($backendProcessId) {
        Write-Host ("Backend: running, PID {0}, http://127.0.0.1:{1}" -f $backendProcessId, $BackendPort)
    } elseif ($backendPidFromFile) {
        Write-Host ("Backend: residual process tracked by pid file, PID {0}" -f $backendPidFromFile)
    } else {
        Write-Host "Backend: stopped"
    }
}

switch ($Action) {
    "start" {
        Assert-Prerequisites
        Ensure-BackendEnv
        Invoke-BackendMigrations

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

        if (-not $NoBrowser) {
            Start-Process ("http://localhost:{0}" -f $FrontendPort)
        }
    }
    "stop" {
        Stop-ServiceByPort -Port $FrontendPort -PidFile $FrontendPidFile -Name "frontend"
        Stop-ServiceByPort -Port $BackendPort -PidFile $BackendPidFile -Name "backend"
    }
    "status" {
        Show-Status
    }
}
