[CmdletBinding()]
param(
    [switch]$PackageOnly,
    [string]$HostName,
    [int]$Port,
    [string]$UserName,
    [string]$RemoteDirectory = "~/saferemix-upload"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $ProjectRoot
$Python = if (Test-Path ".venv\Scripts\python.exe") {
    ".venv\Scripts\python.exe"
} else {
    "python"
}
$Stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$PackagePath = Join-Path $ProjectRoot "runtime\cloud_packages\saferemix-cloud-$Stamp.zip"

& $Python scripts\package_for_cloud.py --output $PackagePath
if ($LASTEXITCODE -ne 0) { throw "Cloud package creation failed." }

Add-Type -AssemblyName System.IO.Compression.FileSystem
$Archive = [System.IO.Compression.ZipFile]::OpenRead($PackagePath)
try {
    Write-Host "Files prepared for upload:"
    $Archive.Entries | ForEach-Object { Write-Host "  $($_.FullName) ($($_.Length) bytes)" }
} finally {
    $Archive.Dispose()
}

if ($PackageOnly) {
    Write-Host "Package-only mode complete: $PackagePath"
    exit 0
}

if (-not $HostName -or -not $Port -or -not $UserName) {
    throw "Missing upload parameters. Example: .\scripts\sync_to_cloud.ps1 -HostName '<host>' -Port <port> -UserName '<user>'"
}
if ($Port -lt 1 -or $Port -gt 65535) { throw "Port must be between 1 and 65535." }
if ($HostName -notmatch '^[A-Za-z0-9.\[\]:-]+$') { throw "HostName contains unsupported characters." }
if ($UserName -notmatch '^[A-Za-z0-9._-]+$') { throw "UserName contains unsupported characters." }
if ($RemoteDirectory -notmatch '^[A-Za-z0-9_./~-]+$') {
    throw "RemoteDirectory contains unsupported characters."
}

if (-not (Get-Command scp -ErrorAction SilentlyContinue)) {
    throw "scp is not available. Install the Windows OpenSSH Client or use -PackageOnly."
}
if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
    throw "ssh is not available. Install the Windows OpenSSH Client or use -PackageOnly."
}
Write-Host "No password or private key is stored by this script."
Write-Host "Creating remote directory and uploading to ${UserName}@${HostName}:${RemoteDirectory}"
& ssh -p $Port "${UserName}@${HostName}" "mkdir -p '$RemoteDirectory'"
if ($LASTEXITCODE -ne 0) { throw "Remote directory creation failed." }
& scp -P $Port $PackagePath "${UserName}@${HostName}:${RemoteDirectory}/"
if ($LASTEXITCODE -ne 0) { throw "scp upload failed." }
Write-Host "Upload complete. The remote instance was not stopped or destroyed."
