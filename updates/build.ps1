$ErrorActionPreference='Stop'
$csc=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$bin=Join-Path $PSScriptRoot 'output'
[void][IO.Directory]::CreateDirectory($bin)
$source=Join-Path $PSScriptRoot 'ReleaseCheck.cs'
$test=Join-Path $bin 'CheckTests.exe'
$flags=@('/nologo','/codepage:65001','/platform:x64','/reference:System.Web.Extensions.dll','/reference:System.Windows.Forms.dll')
& $csc @flags /define:CHECK_TESTS /target:exe "/out:$test" $source
if($LASTEXITCODE){throw 'Update test build failed'}
& $test
if($LASTEXITCODE){throw 'Update check tests failed'}
$exe=Join-Path $bin 'CheckUpdates.exe'
& $csc @flags /target:winexe /optimize+ "/out:$exe" $source
if($LASTEXITCODE){throw 'Update helper build failed'}
