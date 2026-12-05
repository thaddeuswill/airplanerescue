# Pushes the built installers in dist\ to itch.io with butler (https://itch.io/docs/butler/).
# Run tools\build_release.ps1 first. One-time: install butler and run `butler login`.
# Usage: powershell -ExecutionPolicy Bypass -File tools/itch_push.ps1 -Target youruser/airplane-rescue -Tag 1.0.0-rc1
param(
	[Parameter(Mandatory = $true)][string]$Target,  # itch user/game
	[string]$Tag = ""                               # shown on itch as the version, e.g. 1.0.0-rc1
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$version = (Select-String -Path "$root\project.godot" -Pattern '^config/version="(.+)"').Matches[0].Groups[1].Value
if ($Tag -eq "") { $Tag = $version }
$setup = "$root\dist\AirplaneRescue-$version-setup.exe"
$mac = "$root\dist\AirplaneRescue-$version-mac.zip"
foreach ($f in @($setup, $mac)) { if (-not (Test-Path $f)) { throw "Missing $f: run tools\build_release.ps1 first" } }
butler push $setup "${Target}:windows" --userversion $Tag
butler push $mac "${Target}:mac" --userversion $Tag
Write-Host "Pushed $Tag to $Target (channels: windows, mac)"
