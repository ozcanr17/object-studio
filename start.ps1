$ErrorActionPreference = 'Stop'
$localPython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
$main = Join-Path $PSScriptRoot 'main.py'
if (Test-Path -LiteralPath $localPython) {
    & $localPython $main @args
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3.11 $main @args
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python $main @args
} else {
    Write-Error 'Python 3.11 is unavailable. See docs/offline_setup.md.'
}
exit $LASTEXITCODE
