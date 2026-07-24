param(
    [string]$Destination = (Join-Path $env:USERPROFILE '.codex\skills\project-memory'),
    [switch]$Force
)

$Source = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Test-Path -LiteralPath $Destination) {
    if (-not $Force) {
        throw "Destination already exists: $Destination. Re-run with -Force to replace it."
    }
    Remove-Item -LiteralPath $Destination -Recurse -Force
}

New-Item -ItemType Directory -Path $Destination -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $Source 'SKILL.md') -Destination $Destination
Copy-Item -LiteralPath (Join-Path $Source 'agents') -Destination $Destination -Recurse
Copy-Item -LiteralPath (Join-Path $Source 'scripts') -Destination $Destination -Recurse
Copy-Item -LiteralPath (Join-Path $Source 'references') -Destination $Destination -Recurse
Write-Output "Installed Project Memory Skill to $Destination"
