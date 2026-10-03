param(
    [Parameter(Mandatory = $true)]
    [string]$SourceAccountRoot,
    [Parameter(Mandatory = $true)]
    [string]$Destination,
    [string]$AgentId = "MID-13756650U1789119-D6A076-6967-501B52"
)

$ErrorActionPreference = "Stop"
$skills = @("skill-finder", "skill-creator", "self-improvement", "accio-mcp-cli", "image-prompt-guide")

if (-not (Test-Path -LiteralPath $SourceAccountRoot)) {
    throw "Source account root not found: $SourceAccountRoot"
}
if (Test-Path -LiteralPath $Destination) {
    throw "Destination already exists. Use a new staging path: $Destination"
}

New-Item -ItemType Directory -Path "$Destination\skills" -Force | Out-Null
New-Item -ItemType Directory -Path "$Destination\source-settings" -Force | Out-Null

foreach ($name in $skills) {
    $source = Join-Path $SourceAccountRoot "skills\$name"
    if (-not (Test-Path -LiteralPath "$source\SKILL.md")) {
        throw "Missing required skill: $source"
    }
    & robocopy $source "$Destination\skills\$name" /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -gt 7) {
        throw "robocopy failed for $name with exit code $LASTEXITCODE"
    }
}

$core = Join-Path $SourceAccountRoot "agents\$AgentId\agent-core"
foreach ($name in @("AGENTS.md", "SOUL.md")) {
    Copy-Item -LiteralPath "$core\$name" -Destination "$Destination\source-settings\$name"
}

Write-Host "Copied portable skill content. Recreate portable-agent.json, IDENTITY.md, BOOTSTRAP.md, and skills-registry.json with relative paths before validation."
Write-Host "Do not copy USER.md, MEMORY.md, diary, sessions, databases, permissions audit logs, connectors, store_auth, or plugin caches."
