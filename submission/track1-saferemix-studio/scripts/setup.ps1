$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot

$version = python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0) {
    throw "Python could not be executed. Install Python 3.10 or newer."
}
$supported = python -c "import sys; print('yes' if sys.version_info >= (3, 10) else 'no')"
if ($LASTEXITCODE -ne 0) {
    throw "Python version detection failed."
}
if ($supported -ne "yes") {
    throw "Python 3.10 or newer is required. Detected: $version"
}

if (-not (Test-Path ".venv")) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed." }
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
& .\.venv\Scripts\python.exe -m pip install -r requirements-cpu.txt
if ($LASTEXITCODE -ne 0) { throw "CPU dependency installation failed." }
& .\.venv\Scripts\python.exe -m pip install --no-deps --editable .
if ($LASTEXITCODE -ne 0) { throw "SafeRemix editable installation failed." }

Write-Host "SafeRemix CPU environment is ready with Python $version."
Write-Host "Next: .\scripts\run.ps1"
