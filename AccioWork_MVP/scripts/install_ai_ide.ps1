param(
    [Parameter(Mandatory = $true)]
    [string]$TargetWorkspace,
    [string]$PackageName = "AccioWork_MVP"
)

$ErrorActionPreference = "Stop"
$source = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$targetRoot = [IO.Path]::GetFullPath($TargetWorkspace)
$targetPackage = Join-Path $targetRoot $PackageName
$agentsFile = Join-Path $targetRoot "AGENTS.md"
$begin = "<!-- ACCIO_PORTABLE_SKILLS:BEGIN -->"
$end = "<!-- ACCIO_PORTABLE_SKILLS:END -->"

if (-not (Test-Path -LiteralPath $targetRoot)) {
    throw "Target workspace does not exist: $targetRoot"
}
$sourceFull = [IO.Path]::GetFullPath($source).TrimEnd('\')
$targetFull = [IO.Path]::GetFullPath($targetPackage).TrimEnd('\')
$alreadyPlaced = $sourceFull.Equals($targetFull, [StringComparison]::OrdinalIgnoreCase)

if (-not $alreadyPlaced) {
    if (Test-Path -LiteralPath $targetPackage) {
        throw "Target package already exists: $targetPackage"
    }
    New-Item -ItemType Directory -Path $targetPackage | Out-Null
    & robocopy $source $targetPackage /E /COPY:DAT /DCOPY:DAT /XD ".venv" "__pycache__" /XF "*.pyc" /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -gt 7) {
        throw "Package copy failed with robocopy exit code $LASTEXITCODE"
    }
}

$integration = Get-Content -LiteralPath (Join-Path $targetPackage "IDE-INTEGRATION.md") -Raw -Encoding UTF8
$pattern = [regex]::Escape($begin) + "[\s\S]*?" + [regex]::Escape($end)
$match = [regex]::Match($integration, $pattern)
if (-not $match.Success) {
    throw "Integration block not found"
}

if (Test-Path -LiteralPath $agentsFile) {
    $existing = Get-Content -LiteralPath $agentsFile -Raw -Encoding UTF8
    if ($existing.Contains($begin)) {
        throw "AGENTS.md already contains the portable Accio integration block"
    }
    Add-Content -LiteralPath $agentsFile -Value ("`r`n`r`n" + $match.Value + "`r`n") -Encoding UTF8
} else {
    Set-Content -LiteralPath $agentsFile -Value ("# AI Agent Instructions`r`n`r`n" + $match.Value + "`r`n") -Encoding UTF8
}

Write-Host "Installed package: $targetPackage"
Write-Host "Updated entry rule: $agentsFile"
Write-Host "Run: python $PackageName\tests\test_ide_bridge.py"
