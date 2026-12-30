#Requires -Version 5.1
param(
    [string]$Version = "0.1.0",
    [string]$Repo = $env:BSERVE_REPO,
    [string]$InstallDir = "$env:LOCALAPPDATA\Programs\bserve"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not $Repo) {
    Write-Error "Set -Repo <owner>/<repo> or `$env:BSERVE_REPO to download a published release, or build from source."
    exit 1
}

$archive = "bserve-$Version-windows-x86_64.zip"
$base = "https://github.com/$Repo/releases/download/v$Version"
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("bserve-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmp | Out-Null

try {
    $zipPath = Join-Path $tmp $archive
    $sumsPath = Join-Path $tmp "SHA256SUMS.txt"
    Invoke-WebRequest -Uri "$base/$archive" -OutFile $zipPath -UseBasicParsing
    Invoke-WebRequest -Uri "$base/SHA256SUMS.txt" -OutFile $sumsPath -UseBasicParsing

    $line = Get-Content $sumsPath | Where-Object { $_ -match ([regex]::Escape($archive) + '$') } | Select-Object -First 1
    if (-not $line) {
        throw "Checksum entry missing for $archive"
    }
    $expected = ($line -split '\s+')[0].ToLowerInvariant()
    $actual = (Get-FileHash -Path $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($expected -ne $actual) {
        throw "SHA-256 mismatch for $archive (expected $expected, got $actual)"
    }

    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
    Expand-Archive -Path $zipPath -DestinationPath $InstallDir -Force
    Write-Host "Installed bserve v$Version to $InstallDir"
} finally {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}
