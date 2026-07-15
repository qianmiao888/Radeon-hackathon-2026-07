$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "The project virtual environment is missing. Run .\scripts\setup.ps1 first."
}
if (-not $env:SAFEREMIX_BACKEND) {
    $env:SAFEREMIX_BACKEND = "cpu"
}

& .\.venv\Scripts\python.exe app.py @args
exit $LASTEXITCODE
