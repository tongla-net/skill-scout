# skill-scout installer (Windows PowerShell 5.1+)
# Installs this repo's runtime payload into detected agent skill directories.
# Usage: powershell -ExecutionPolicy Bypass -File install.ps1 [-Force]
param([switch]$Force)

$ErrorActionPreference = "Stop"
$src = $PSScriptRoot
$payload = @("SKILL.md", "declined.md", "proposal-log.jsonl", "references", "scripts")
$agentRoots = @(
    (Join-Path $env:USERPROFILE ".dsh"),
    (Join-Path $env:USERPROFILE ".claude"),
    (Join-Path $env:USERPROFILE ".codex")
)

function Install-To($skillsDir) {
    $dest = Join-Path $skillsDir "skill-scout"
    if (Test-Path $dest) {
        if (-not $Force) {
            Write-Host "[skip] $dest exists (use -Force to update)"
            return $false
        }
        Remove-Item $dest -Recurse -Force
    }
    New-Item -ItemType Directory -Path $dest -Force | Out-Null
    foreach ($item in $payload) {
        $s = Join-Path $src $item
        if (Test-Path $s) { Copy-Item $s (Join-Path $dest $item) -Recurse -Force }
    }
    Write-Host "[ok] installed to $dest"
    return $true
}

$installed = 0
foreach ($agentHome in $agentRoots) {
    if (-not (Test-Path $agentHome)) { continue }  # agent not present on this machine
    $skillsDir = Join-Path $agentHome "skills"
    if (Install-To $skillsDir) { $installed++ }
}
if ($installed -eq 0) {
    # No known agent found; default to Claude Code's directory and create it.
    $fallback = Join-Path $env:USERPROFILE ".claude\skills"
    if (Install-To $fallback) { $installed++ }
}
Write-Host "Done ($installed target(s)). Restart your agent session to reload the skill catalog."
