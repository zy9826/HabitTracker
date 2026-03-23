param(
    [string]$OutputPath = ".\shell-diagnose-report.txt"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Continue"

function Write-Section {
    param([string]$Title)

    Add-Content -Path $OutputPath -Value ""
    Add-Content -Path $OutputPath -Value ("==== {0} ====" -f $Title)
}

function Write-Line {
    param([string]$Value = "")

    Add-Content -Path $OutputPath -Value $Value
}

function Write-CommandResult {
    param(
        [string]$Title,
        [scriptblock]$ScriptBlock
    )

    Write-Section $Title
    try {
        $result = & $ScriptBlock 2>&1
        if ($null -eq $result -or ($result -is [array] -and $result.Count -eq 0)) {
            Write-Line "<no output>"
        } else {
            $result | Out-String | ForEach-Object { Write-Line $_.TrimEnd() }
        }
    } catch {
        Write-Line ("ERROR: {0}" -f $_)
    }
}

if (Test-Path $OutputPath) {
    Remove-Item $OutputPath -Force
}

Write-Line ("Shell Diagnose Report")
Write-Line ("Generated At: {0}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"))
Write-Line ("Current Directory: {0}" -f (Get-Location))

Write-CommandResult -Title "PowerShell Version Table" -ScriptBlock {
    $PSVersionTable
}

Write-CommandResult -Title "PowerShell Executable" -ScriptBlock {
    Get-Process -Id $PID | Select-Object Path, ProcessName, Id
}

Write-CommandResult -Title "Profile Paths" -ScriptBlock {
    [pscustomobject]@{
        CurrentUserCurrentHost = $PROFILE.CurrentUserCurrentHost
        CurrentUserAllHosts    = $PROFILE.CurrentUserAllHosts
        AllUsersCurrentHost    = $PROFILE.AllUsersCurrentHost
        AllUsersAllHosts       = $PROFILE.AllUsersAllHosts
    }
}

Write-CommandResult -Title "Profile Existence" -ScriptBlock {
    [pscustomobject]@{
        CurrentUserCurrentHost = Test-Path $PROFILE.CurrentUserCurrentHost
        CurrentUserAllHosts    = Test-Path $PROFILE.CurrentUserAllHosts
        AllUsersCurrentHost    = Test-Path $PROFILE.AllUsersCurrentHost
        AllUsersAllHosts       = Test-Path $PROFILE.AllUsersAllHosts
    }
}

Write-CommandResult -Title "Environment Variables" -ScriptBlock {
    [pscustomobject]@{
        ComSpec         = [Environment]::GetEnvironmentVariable("ComSpec", "Process")
        PathProcess     = [Environment]::GetEnvironmentVariable("Path", "Process")
        PathUser        = [Environment]::GetEnvironmentVariable("Path", "User")
        PathMachine     = [Environment]::GetEnvironmentVariable("Path", "Machine")
        PATHEXT         = [Environment]::GetEnvironmentVariable("PATHEXT", "Process")
        TERM_PROGRAM    = [Environment]::GetEnvironmentVariable("TERM_PROGRAM", "Process")
        WT_SESSION      = [Environment]::GetEnvironmentVariable("WT_SESSION", "Process")
        PROMPT          = [Environment]::GetEnvironmentVariable("PROMPT", "Process")
    }
}

Write-CommandResult -Title "PowerShell Command Resolution" -ScriptBlock {
    Get-Command powershell, pwsh, cmd | Select-Object Name, CommandType, Source, Version, Path
}

Write-CommandResult -Title "Command Processor AutoRun HKCU" -ScriptBlock {
    reg query "HKCU\Software\Microsoft\Command Processor" /v AutoRun
}

Write-CommandResult -Title "Command Processor AutoRun HKLM" -ScriptBlock {
    reg query "HKLM\Software\Microsoft\Command Processor" /v AutoRun
}

Write-CommandResult -Title "Terminal Profiles from VS Code Settings" -ScriptBlock {
    $paths = @(
        "$env:APPDATA\Code\User\settings.json",
        "$env:APPDATA\Cursor\User\settings.json"
    )

    foreach ($path in $paths) {
        if (Test-Path $path) {
            Write-Output ("--- {0} ---" -f $path)
            Get-Content $path
        }
    }
}

Write-CommandResult -Title "Test cmd.exe Invocation" -ScriptBlock {
    cmd.exe /d /c echo CMD_OK
}

Write-CommandResult -Title "Test powershell.exe Invocation" -ScriptBlock {
    powershell.exe -NoLogo -NoProfile -Command "$PSVersionTable.PSVersion.ToString()"
}

Write-CommandResult -Title "Test pwsh.exe Invocation" -ScriptBlock {
    pwsh.exe -NoLogo -NoProfile -Command "$PSVersionTable.PSVersion.ToString()"
}

Write-CommandResult -Title "PATH Lookup for Shell Binaries" -ScriptBlock {
    where.exe powershell
    where.exe pwsh
    where.exe cmd
}

Write-CommandResult -Title "Suspicious Shell Wrapper Files in PATH" -ScriptBlock {
    $candidates = @()
    $pathEntries = ([Environment]::GetEnvironmentVariable("Path", "Process") -split ";") | Where-Object { $_ }
    foreach ($entry in $pathEntries) {
        if (Test-Path $entry) {
            $matches = Get-ChildItem -Path $entry -Filter "pwsh*" -ErrorAction SilentlyContinue
            $matches += Get-ChildItem -Path $entry -Filter "powershell*" -ErrorAction SilentlyContinue
            foreach ($match in $matches) {
                $candidates += [pscustomobject]@{
                    Name = $match.Name
                    FullName = $match.FullName
                }
            }
        }
    }
    $candidates | Sort-Object FullName -Unique
}

Write-Section "Summary"
Write-Line "1. Check whether ComSpec points to C:\Windows\System32\cmd.exe"
Write-Line "2. Check whether AutoRun exists under Command Processor"
Write-Line "3. Check whether shell resolution prefers *.cmd wrappers instead of *.exe"
Write-Line "4. Check whether VS Code/Cursor terminal settings point to pwsh.exe with -NoProfile"

Write-Host ("Report written to: {0}" -f (Resolve-Path $OutputPath))
