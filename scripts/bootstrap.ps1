#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Windows + WSL2 Ubuntu bootstrapper for the Motion Studio + YouTube Harness.
.DESCRIPTION
  Runs inside Windows PowerShell to bridge Windows Claude Desktop with the WSL2 Ubuntu repo,
  generate %APPDATA%\Claude\claude_desktop_config.json, and package Claude Desktop skills.
#>
param(
    [string]$WslDistro = "Ubuntu-26.04",
    [switch]$WriteDesktop,
    [switch]$IncludeBlender
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

Write-Host "=== Windows + WSL2 Motion Studio Bootstrap ===" -ForegroundColor Cyan
Write-Host "Repo Path: $RepoRoot"

# Convert UNC \\wsl.localhost\<distro>\home\... to POSIX /home/... if running from WSL UNC share
$WslRepoPosix = $null
if ($RepoRoot -match "^\\\\wsl(?:\.localhost|\$)\\([^\\]+)(.+)$") {
    $WslDistro = $Matches[1]
    $WslRepoPosix = ($Matches[2] -replace "\\", "/")
}

if ($WslRepoPosix) {
    Write-Host "Detected WSL2 UNC repo inside distro '$WslDistro': $WslRepoPosix" -ForegroundColor Green
    $flags = @("--target", "wsl", "--wsl-distro", $WslDistro)
    if ($IncludeBlender) { $flags += "--include-blender" }
    if ($WriteDesktop) { $flags += "--write-desktop" }

    wsl.exe -d $WslDistro -- python3 "$WslRepoPosix/harness/mcp_motion_harness.py" --doctor
    wsl.exe -d $WslDistro -- python3 "$WslRepoPosix/harness/package_desktop_skills.py"
    wsl.exe -d $WslDistro -- python3 "$WslRepoPosix/harness/config_generator.py" @flags
} else {
    Write-Host "Running in native Windows directory." -ForegroundColor Yellow
    $flags = @("--target", "windows")
    if ($IncludeBlender) { $flags += "--include-blender" }
    if ($WriteDesktop) { $flags += "--write-desktop" }

    python "$RepoRoot\harness\mcp_motion_harness.py" --doctor
    python "$RepoRoot\harness\package_desktop_skills.py"
    python "$RepoRoot\harness\config_generator.py" @flags
}

Write-Host ""
Write-Host "Done! Restart Claude Desktop if you updated claude_desktop_config.json." -ForegroundColor Cyan
