param([string]$Script)

$ErrorActionPreference = 'Stop'
$checkout = Split-Path -Parent $PSScriptRoot
$jar = Join-Path $checkout '.tools/sikulixide-2.0.5-win.jar'
if (!(Test-Path -LiteralPath $jar)) {
    throw 'SikuliX 2.0.5 JAR dosyasını .tools klasörüne yerleştirin.'
}

$java = 'java'
if ($env:JAVA_HOME) {
    $java = Join-Path $env:JAVA_HOME 'bin/java.exe'
} else {
    $bundled = Get-ChildItem (Join-Path $checkout '.tools/java11') -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name | Select-Object -Last 1
    if ($bundled) { $java = Join-Path $bundled.FullName 'bin/java.exe' }
}

$sikuliHome = (New-Item -ItemType Directory -Force (Join-Path $checkout '.tools/sikulix-home')).FullName
New-Item -ItemType Directory -Force (Join-Path $sikuliHome 'Sikulix/SikulixStore') | Out-Null
$originalAppData = $env:APPDATA
$originalCheckout = $env:OBJECT_STUDIO_CHECKOUT
$env:APPDATA = $sikuliHome
$env:OBJECT_STUDIO_CHECKOUT = $checkout
try {
    $arguments = @(
        '--add-opens=java.desktop/javax.swing.plaf.basic=ALL-UNNAMED'
        '--add-opens=java.base/sun.nio.ch=ALL-UNNAMED'
        '--add-opens=java.base/java.io=ALL-UNNAMED'
        "-Duser.home=$sikuliHome"
        '-Duser.language=en'
        '-Duser.country=US'
        '-Dfile.encoding=UTF-8'
        '-Dpython.cachedir.skip=true'
        '-Dsikuli.IDE_should_run'
        '-cp'
        $jar
        'org.sikuli.ide.SikulixIDE'
    )
    if ($Script) { $arguments += @('-r', (Resolve-Path -LiteralPath $Script).Path) }
    & $java @arguments
    exit $LASTEXITCODE
} finally {
    $env:APPDATA = $originalAppData
    $env:OBJECT_STUDIO_CHECKOUT = $originalCheckout
}
