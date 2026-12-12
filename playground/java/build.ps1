param([string]$JavaHome = $env:JAVA_HOME)
$ErrorActionPreference = 'Stop'
$javac = 'javac'
$jar = 'jar'
if ($JavaHome) {
    $javac = Join-Path $JavaHome 'bin/javac.exe'
    $jar = Join-Path $JavaHome 'bin/jar.exe'
}
$output = Join-Path $PSScriptRoot 'build'
$classes = Join-Path $output 'classes'
New-Item -ItemType Directory -Force -Path $classes | Out-Null
& $javac --release 11 -encoding UTF-8 -d $classes (Join-Path $PSScriptRoot 'src/Playground.java') (Join-Path $PSScriptRoot 'src/AwtPlayground.java')
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $jar --create --file (Join-Path $output 'playground.jar') --main-class Playground -C $classes .
exit $LASTEXITCODE
