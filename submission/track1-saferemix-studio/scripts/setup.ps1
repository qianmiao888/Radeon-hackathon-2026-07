$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot

$version = python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
$supported = python -c "import sys; print('yes' if sys.version_info >= (3, 10) else 'no')"
if ($supported -ne "yes") {
    throw "Python 3.10 or newer is required. Detected: $version"
}

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements-cpu.txt
& .\.venv\Scripts\python.exe -m pip install --no-deps --editable .

Write-Host "SafeRemix CPU environment is ready with Python $version."
Write-Host "Next: .\scripts\run.ps1"
