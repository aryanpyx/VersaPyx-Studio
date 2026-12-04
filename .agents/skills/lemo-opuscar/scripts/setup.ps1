# Lemo-Opuscar Windows readiness check & environment setup helper
param(
    [switch]$InstallVoiceTier,
    [switch]$InstallMusicTier
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..\..\..")
$Lib = Join-Path $RepoRoot "integrations\repos\lemo-opuscar"
$env:LEMO_OPUSCAR_HOME = $Lib

if (-not (Test-Path (Join-Path $Lib "AGENTS.md"))) {
    throw "Lemo-Opuscar repository not found at $Lib"
}

$PwChrome = Get-ChildItem (Join-Path $env:LOCALAPPDATA "ms-playwright") -Recurse -Filter "chrome-headless-shell.exe" -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1
if ($PwChrome) {
    $env:PLAYWRIGHT_CHROME = $PwChrome.FullName
}

$VenvPy = Join-Path $Lib ".venv\Scripts\python.exe"
if ($InstallVoiceTier) {
    & uv pip install --python $VenvPy -r (Join-Path $Lib "requirements-voice.txt")
}
if ($InstallMusicTier) {
    & uv pip install --python $VenvPy -r (Join-Path $Lib "requirements-music.txt")
}

Write-Output "LIB=$Lib"
Write-Output "VENV_PY=$(Test-Path $VenvPy)"
Write-Output "NODE_MODULES=$(Test-Path (Join-Path $Lib 'node_modules\playwright-core'))"
Write-Output "PLAYWRIGHT_CHROME=$($env:PLAYWRIGHT_CHROME)"
