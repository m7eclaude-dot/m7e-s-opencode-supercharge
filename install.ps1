param(
  [string]$ProjectPath,
  [switch]$Force
)
$ErrorActionPreference = "Stop"
$Source = Join-Path $PSScriptRoot "supercode"
if ($ProjectPath) {
  $Destination = Join-Path $ProjectPath ".opencode/skills/supercode"
} else {
  $Destination = Join-Path $HOME ".config/opencode/skills/supercode"
}
if ((Test-Path $Destination) -and -not $Force) {
  throw "Already exists: $Destination. Use -Force to replace it."
}
$Parent = Split-Path $Destination -Parent
New-Item -ItemType Directory -Force -Path $Parent | Out-Null
if (Test-Path $Destination) { Remove-Item -Recurse -Force $Destination }
Copy-Item -Recurse $Source $Destination
Write-Host "Installed Supercode skill to: $Destination"
Write-Host "Start a new OpenCode session and invoke it with: @supercode"
