# Intended for disposable Windows CI/VM only, not a user's desktop.
[CmdletBinding()]
param()
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    if ($env:CI -ne "true") { throw "Use a disposable Windows CI runner." }
    $target = Join-Path $env:RUNNER_TEMP "ChatLens-Installed-Smoke"
    if (Test-Path -LiteralPath $target) { throw "Clean test destination required." }
    $setup = Join-Path $PWD "dist\installer\ChatLens-0.1.0-preview-win-x64-setup.exe"
    $args = @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", ('/DIR="' + $target + '"'), "/TASKS=")
    $process = Start-Process $setup -ArgumentList $args -PassThru
    if (-not $process.WaitForExit(180000)) { $process.Kill(); throw "Installer timed out." }
    if ($process.ExitCode -ne 0) { throw "Installer failed." }
    $env:QT_QPA_PLATFORM = "offscreen"
    $env:QT_QUICK_BACKEND = "software"
    $result = Join-Path $PWD "dist\verification\installed-smoke.json"
    $installed = Join-Path $target "ChatLens.exe"
    $app = Start-Process $installed -ArgumentList @("--packaging-smoke",('"' + $result + '"')) -PassThru
    if (-not $app.WaitForExit(120000)) { $app.Kill(); throw "Installed startup timed out." }
    if ($app.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $result)) { throw "Installed application failed." }
    if ((Get-Content -LiteralPath $result -Raw | ConvertFrom-Json).status -ne "passed") { throw "Installed application smoke not passed." }
    $uninstaller = Join-Path $target "unins000.exe"
    $remove = Start-Process $uninstaller -ArgumentList @("/VERYSILENT","/SUPPRESSMSGBOXES","/NORESTART") -PassThru
    if (-not $remove.WaitForExit(180000)) { $remove.Kill(); throw "Uninstall timed out." }
    if ($remove.ExitCode -ne 0) { throw "Uninstall failed." }
    if (Test-Path -LiteralPath $installed) { throw "Uninstall did not remove executable." }
    '{"status":"passed","install":"passed","installed_smoke":"passed","uninstall":"passed"}' | Set-Content dist/verification/installer-lifecycle.json
} finally {
    Pop-Location
}
