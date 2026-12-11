param(
    [switch]$Hook,
    [switch]$Force,
    [ValidateSet('preview','release')][string]$Mode = 'preview',
    [string]$Python = $env:THESIS_PYTHON
)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$env:UV_CACHE_DIR = Join-Path $projectRoot 'temp/uv_cache'
$env:PYTHONIOENCODING = 'utf-8'
$gateArguments = @((Join-Path $PSScriptRoot 'thesis_build_gate.py'), '--mode', $Mode)
if ($Hook) { $gateArguments += '--hook' }
if ($Force) { $gateArguments += '--force' }
if ($Python) {
    & $Python @gateArguments
} elseif (Get-Command uv -ErrorAction SilentlyContinue) {
    & uv run --offline --no-project --python 3.12 --with PyYAML python @gateArguments
} else {
    & python @gateArguments
}
exit $LASTEXITCODE
