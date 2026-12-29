[CmdletBinding()]
param(
    [string]$Python = "python",
    [switch]$SkipInstaller
)
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
if ($env:OS -ne "Windows_NT") { throw "Requires native Windows x64." }
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    & $Python -c "import sys,struct; assert sys.platform == 'win32' and struct.calcsize('P') == 8"
    if ($LASTEXITCODE -ne 0) { throw "64-bit Windows Python 3.11+ required." }
    & $Python -m venv .build-venv
    if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed." }
    $py = Join-Path $PWD ".build-venv\Scripts\python.exe"
    & $py -m pip install -e ".[test]" -r packaging/requirements-build.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
    $env:QT_QPA_PLATFORM = "offscreen"
    $env:QT_QUICK_BACKEND = "software"
    & $py -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw "Source tests failed." }
    & $py packaging/create_icon.py
    if ($LASTEXITCODE -ne 0) { throw "Icon generation failed." }
    & $py -m PyInstaller --noconfirm --clean packaging/ChatLens.spec
    if ($LASTEXITCODE -ne 0) { throw "Freezing failed." }
    & .\updates\build.ps1
    Copy-Item -LiteralPath updates\output\CheckUpdates.exe -Destination dist\ChatLens -Force
    New-Item -ItemType Directory -Force dist/verification | Out-Null
    & $py -m pip freeze | Set-Content dist/verification/build-dependencies.txt
    $result = Join-Path $PWD "dist\verification\frozen-smoke.json"
    Remove-Item -LiteralPath $result -ErrorAction SilentlyContinue
    $exe = Join-Path $PWD "dist\ChatLens\ChatLens.exe"
    $p = Start-Process $exe -ArgumentList @("--packaging-smoke",('"' + $result + '"')) -PassThru
    if (-not $p.WaitForExit(120000)) { $p.Kill(); throw "Frozen startup timeout." }
    if ($p.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $result)) { throw "Frozen smoke failed." }
    if ((Get-Content -LiteralPath $result -Raw | ConvertFrom-Json).status -ne "passed") { throw "Frozen smoke not passed." }
    if (-not $SkipInstaller) {
        $iscc = Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"
        if (-not (Test-Path -LiteralPath $iscc)) { throw "Install official Inno Setup 6.4+ before running." }
        & $iscc packaging/ChatLens.iss
        if ($LASTEXITCODE -ne 0) { throw "Installer compiler failed." }
        $installer = Get-Item "dist\installer\ChatLens-0.1.0-preview-win-x64-setup.exe"
        Get-FileHash -Algorithm SHA256 $installer.FullName | Format-List | Out-File dist/verification/installer-sha256.txt
    }
} finally {
    Pop-Location
}
