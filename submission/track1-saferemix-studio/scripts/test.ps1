$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "The project virtual environment is missing. Run .\scripts\setup.ps1 first."
}
$env:SAFEREMIX_BACKEND = "cpu"
& .\.venv\Scripts\python.exe -m pytest
if ($LASTEXITCODE -ne 0) { throw "pytest failed." }
& .\.venv\Scripts\python.exe scripts\smoke_test.py
if ($LASTEXITCODE -ne 0) { throw "The CPU smoke test failed." }
