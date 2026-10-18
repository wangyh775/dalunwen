param([switch]$Hook, [switch]$Force)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$env:UV_CACHE_DIR = Join-Path $projectRoot 'temp/uv_cache'
$env:PYTHONIOENCODING = 'utf-8'
$gateArguments = @((Join-Path $PSScriptRoot 'thesis_build_gate.py'))
if ($Hook) { $gateArguments += '--hook' }
if ($Force) { $gateArguments += '--force' }
& uv run --offline --no-project --python 'C:/Users/29006/AppData/Local/Programs/Python/Python312/python.exe' python @gateArguments
exit $LASTEXITCODE
