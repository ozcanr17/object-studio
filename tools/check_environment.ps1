# Read-only general development environment inventory.
$ErrorActionPreference = 'Continue'
Write-Output '=== Windows / architecture ==='
[Environment]::OSVersion.VersionString
[Environment]::Is64BitOperatingSystem
$env:PROCESSOR_ARCHITECTURE
Write-Output '=== Commands ==='
foreach ($name in @('py','python','python3','java','javac','jar','git','codex','ssh')) {
    if (Get-Command $name -ErrorAction SilentlyContinue) { Write-Output "$name : FOUND" } else { Write-Output "$name : NOT FOUND" }
}
if (Get-Command py -ErrorAction SilentlyContinue) { & py -0p }
if (Get-Command python -ErrorAction SilentlyContinue) {
    & python --version
    foreach ($module in @('PyQt5','PySide6','tkinter','sqlite3','venv')) {
        & python -c "import $module" 2>$null
        if ($LASTEXITCODE -eq 0) { Write-Output "$module : OK" } else { Write-Output "$module : NOT AVAILABLE" }
    }
    & python -c "from PyQt5.QtCore import QT_VERSION_STR, PYQT_VERSION_STR; print('Qt', QT_VERSION_STR, 'PyQt', PYQT_VERSION_STR)" 2>$null
}
if (Get-Command java -ErrorAction SilentlyContinue) { & java -version }
if (Get-Command javac -ErrorAction SilentlyContinue) { & javac -version }
Write-Output '=== Finished; no installation or configuration change ==='
