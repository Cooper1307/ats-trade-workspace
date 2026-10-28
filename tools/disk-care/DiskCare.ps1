<#
.SYNOPSIS
    ATS DiskCare - reusable Windows disk cleanup & space analyzer.

.DESCRIPTION
    Reads the local machine profile (OS, drives, admin rights, browser installs),
    scans a configurable list of safe junk categories, and optionally deletes them.
    Never touches personal folders (Desktop / Documents / Downloads / Pictures),
    Windows\Installer, WinSxS, or any drive root.

.PARAMETER Mode
    Scan    - measure only, delete nothing (default)
    Clean   - measure, then delete the selected categories
    Analyze - find the biggest folders under a root (default C:\) for manual review

.PARAMETER Categories
    Category names to include. Empty = all level-1 categories from the config.

.PARAMETER IncludeRecycleBin
    Also empty the Recycle Bin (irreversible, opt-in only).

.PARAMETER KeepRecentHours
    Override the per-category "skip files modified in the last N hours" safety window.

.PARAMETER AnalyzeRoot
    Root folder for -Mode Analyze. Default C:\

.PARAMETER Top
    How many folders to list in Analyze mode. Default 15.

.EXAMPLE
    .\DiskCare.ps1
    .\DiskCare.ps1 -Mode Clean
    .\DiskCare.ps1 -Mode Clean -IncludeRecycleBin
    .\DiskCare.ps1 -Mode Analyze -AnalyzeRoot C:\Users\Lenovo\AppData
#>
[CmdletBinding()]
param(
    [ValidateSet('Scan','Clean','Analyze')]
    [string]$Mode = 'Scan',

    [string[]]$Categories = @(),

    [switch]$IncludeRecycleBin,

    [int]$KeepRecentHours = -1,

    [string]$AnalyzeRoot = 'C:\',

    [int]$Top = 15,

    [string]$ConfigPath
)

$ErrorActionPreference = 'Continue'
$script:Started = Get-Date
$script:Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$script:LogDir = Join-Path $script:Root 'logs'

if (-not $ConfigPath) { $ConfigPath = Join-Path $script:Root 'disk-care.config.json' }

# ---------------------------------------------------------------- helpers

function Write-Head([string]$Text) {
    Write-Host ''
    Write-Host ('=' * 72) -ForegroundColor DarkGray
    Write-Host $Text -ForegroundColor Cyan
    Write-Host ('=' * 72) -ForegroundColor DarkGray
}

function Format-Size([double]$Bytes) {
    if ($Bytes -ge 1GB) { return '{0:N2} GB' -f ($Bytes / 1GB) }
    if ($Bytes -ge 1MB) { return '{0:N1} MB' -f ($Bytes / 1MB) }
    if ($Bytes -ge 1KB) { return '{0:N0} KB' -f ($Bytes / 1KB) }
    return '{0:N0} B' -f $Bytes
}

function Expand-Pattern([string]$Pattern) {
    $expanded = [Environment]::ExpandEnvironmentVariables($Pattern)
    if ($expanded -match '[\*\?]') {
        try { return @(Resolve-Path -Path $expanded -ErrorAction Stop -WarningAction SilentlyContinue | ForEach-Object { $_.Path }) }
        catch { return @() }
    }
    # Directory.Exists / File.Exists never throw on ACL-denied paths
    if ([System.IO.Directory]::Exists($expanded) -or [System.IO.File]::Exists($expanded)) { return @($expanded) }
    return @()
}

function Test-UnsafeTarget([string]$Path) {
    # Guards against environment quirks where TEMP/TMP points at a real project
    # folder, which would otherwise make -Mode Clean delete the user's files.
    $full = [System.IO.Path]::GetFullPath($Path).TrimEnd('\')
    if ($full -match '^[A-Za-z]:$') { return 'drive root' }

    $protected = @($env:USERPROFILE, $env:APPDATA, $env:LOCALAPPDATA,
        (Join-Path $env:USERPROFILE 'Desktop'),
        (Join-Path $env:USERPROFILE 'Documents'),
        (Join-Path $env:USERPROFILE 'Downloads'),
        (Join-Path $env:USERPROFILE 'Pictures'))
    foreach ($p in $protected) {
        if ($p -and $full -eq [System.IO.Path]::GetFullPath($p).TrimEnd('\')) { return 'protected user folder' }
    }

    if ([System.IO.Directory]::Exists((Join-Path $full '.git'))) { return 'project folder (contains .git)' }
    if ($full -eq [System.IO.Path]::GetFullPath((Get-Location).Path).TrimEnd('\')) { return 'current directory' }
    return $null
}

function Get-DirUsage {
    param([string]$Path, [int]$SkipRecentHours = 0, [datetime]$Cutoff = [datetime]::MinValue)

    $sum = [double]0
    $count = 0
    if (-not [System.IO.Directory]::Exists($Path)) { return @{ Bytes = 0; Files = 0; Exists = $false } }

    # .NET Framework has no EnumerationOptions overload -> explicit stack, skip reparse points
    $stack = New-Object System.Collections.Stack
    $stack.Push($Path)

    while ($stack.Count -gt 0) {
        $dir = $stack.Pop()
        try {
            foreach ($f in [System.IO.Directory]::EnumerateFiles($dir)) {
                try {
                    $info = New-Object System.IO.FileInfo $f
                    if ($SkipRecentHours -gt 0 -and $info.LastWriteTime -gt $Cutoff) { continue }
                    $sum += $info.Length
                    $count++
                } catch { }
            }
        } catch { }

        try {
            foreach ($sub in [System.IO.Directory]::EnumerateDirectories($dir)) {
                try {
                    $attr = [System.IO.File]::GetAttributes($sub)
                    if (($attr -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { continue }
                    $stack.Push($sub)
                } catch { }
            }
        } catch { }
    }
    return @{ Bytes = $sum; Files = $count; Exists = $true }
}

function Get-EnvironmentProfile {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

    $os = Get-CimInstance -ClassName Win32_OperatingSystem -ErrorAction SilentlyContinue
    $cs = Get-CimInstance -ClassName Win32_ComputerSystem -ErrorAction SilentlyContinue

    $drives = @()
    foreach ($d in (Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue)) {
        if ($null -eq $d.Free) { continue }
        $drives += [pscustomobject]@{
            Name       = $d.Name
            TotalGB    = [math]::Round((($d.Used + $d.Free) / 1GB), 1)
            UsedGB     = [math]::Round(($d.Used / 1GB), 1)
            FreeGB     = [math]::Round(($d.Free / 1GB), 1)
            FreePercent = if (($d.Used + $d.Free) -gt 0) { [math]::Round(($d.Free / ($d.Used + $d.Free)) * 100, 1) } else { 0 }
        }
    }

    $browsers = @()
    $browserProbes = @{
        'Edge'    = "$env:LOCALAPPDATA\Microsoft\Edge\User Data"
        'Chrome'  = "$env:LOCALAPPDATA\Google\Chrome\User Data"
        'Firefox' = "$env:APPDATA\Mozilla\Firefox\Profiles"
        'Brave'   = "$env:LOCALAPPDATA\BraveSoftware\Brave-Browser\User Data"
    }
    foreach ($k in $browserProbes.Keys) {
        if (Test-Path -LiteralPath $browserProbes[$k]) { $browsers += $k }
    }

    return [pscustomobject]@{
        Computer      = $env:COMPUTERNAME
        User          = $env:USERNAME
        UserProfile   = $env:USERPROFILE
        IsAdmin       = $isAdmin
        OSName        = if ($os) { $os.Caption } else { 'unknown' }
        OSVersion     = if ($os) { $os.Version } else { [Environment]::OSVersion.Version.ToString() }
        LastBoot      = if ($os) { $os.LastBootUpTime } else { $null }
        RAMGB         = if ($cs) { [math]::Round($cs.TotalPhysicalMemory / 1GB, 1) } else { 0 }
        PowerShell    = $PSVersionTable.PSVersion.ToString()
        Drives        = $drives
        Browsers      = $browsers
        TempPath      = $env:TEMP
    }
}

function Get-BigFolders {
    param([string]$Root, [int]$TopN)

    if (-not (Test-Path -LiteralPath $Root)) { Write-Host "Path not found: $Root" -ForegroundColor Red; return }

    $results = @()
    $children = @(Get-ChildItem -LiteralPath $Root -Directory -Force -ErrorAction SilentlyContinue)

    foreach ($child in $children) {
        $bytes = Get-RobocopySize -Path $child.FullName
        $results += [pscustomobject]@{ Path = $child.FullName; GB = [math]::Round($bytes / 1GB, 2) }
        Write-Host ('  measured {0,-60} {1,10}' -f $child.Name, (Format-Size $bytes)) -ForegroundColor DarkGray
    }

    $results | Sort-Object GB -Descending | Select-Object -First $TopN |
        Format-Table @{n='Size'; e={ '{0:N2} GB' -f $_.GB }}, Path -AutoSize | Out-String -Width 200 | Write-Host
}

function Get-RobocopySize {
    param([string]$Path)
    # NOTE: /NJS must NOT be passed - the "Bytes :" line is part of the job summary.
    $out = & robocopy $Path 'NULL' /L /S /NJH /BYTES /NC /NFL /NDL /XJ /R:0 /W:0 2>$null
    foreach ($line in $out) {
        if ($line -match '^\s*Bytes\s*:\s*(\d+)') { return [double]$Matches[1] }
    }
    return 0
}

# ---------------------------------------------------------------- main

$profileInfo = Get-EnvironmentProfile
$freeBefore = 0
foreach ($d in $profileInfo.Drives) { if ($d.Name -eq 'C') { $freeBefore = $d.FreeGB } }

Write-Head "ATS DiskCare  |  mode=$Mode  |  $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host ("Host      : {0}  user={1}  admin={2}" -f $profileInfo.Computer, $profileInfo.User, $profileInfo.IsAdmin)
Write-Host ("OS        : {0} (build {1})  RAM={2} GB" -f $profileInfo.OSName, $profileInfo.OSVersion, $profileInfo.RAMGB)
Write-Host ("PowerShell: {0}" -f $profileInfo.PowerShell)
Write-Host ("Browsers  : {0}" -f (($profileInfo.Browsers -join ', ')))
Write-Host ''
Write-Host 'Drives:' -ForegroundColor Yellow
$profileInfo.Drives | Format-Table @{n='Drive';e={$_.Name}}, @{n='Total';e={"$($_.TotalGB) GB"}}, @{n='Used';e={"$($_.UsedGB) GB"}}, @{n='Free';e={"$($_.FreeGB) GB"}}, @{n='Free%';e={"$($_.FreePercent)%"}} -AutoSize | Out-String -Width 120 | Write-Host

if ($Mode -eq 'Analyze') {
    Write-Head "Biggest folders under $AnalyzeRoot (robocopy byte count, junctions skipped)"
    Get-BigFolders -Root $AnalyzeRoot -TopN $Top
    return
}

if (-not (Test-Path -LiteralPath $ConfigPath)) {
    Write-Host "Config not found: $ConfigPath" -ForegroundColor Red
    exit 1
}
$config = Get-Content -LiteralPath $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json

$selected = @()
foreach ($cat in $config.categories) {
    if ($Categories.Count -gt 0 -and ($Categories -notcontains $cat.name)) { continue }
    if ($Categories.Count -eq 0 -and [int]$cat.level -ne 1) { continue }
    $selected += $cat
}

# resolve targets
$report = @()
foreach ($cat in $selected) {
    $keep = if ($KeepRecentHours -ge 0) { $KeepRecentHours } else { [int]$cat.keepRecentHours }
    $cutoff = (Get-Date).AddHours(-1 * $keep)

    $targets = @()
    foreach ($p in @($cat.paths)) {
        foreach ($hit in (Expand-Pattern $p)) {
            $why = Test-UnsafeTarget $hit
            if ($why) { Write-Host ("SKIP  {0}  ({1})" -f $hit, $why) -ForegroundColor Yellow; continue }
            $targets += [pscustomobject]@{ Path = $hit; Kind = 'dir'; SkipRecentHours = $keep }
        }
    }
    foreach ($f in @($cat.files)) {
        if (-not $f) { continue }
        foreach ($hit in (Expand-Pattern $f)) {
            $why = Test-UnsafeTarget $hit
            if ($why) { Write-Host ("SKIP  {0}  ({1})" -f $hit, $why) -ForegroundColor Yellow; continue }
            $targets += [pscustomobject]@{ Path = $hit; Kind = 'file'; SkipRecentHours = 0 }
        }
    }

    $bytes = [double]0
    $files = 0
    foreach ($t in $targets) {
        if ($t.Kind -eq 'file') {
            $fi = Get-Item -LiteralPath $t.Path -Force -ErrorAction SilentlyContinue
            if ($fi) { $bytes += $fi.Length; $files++ }
        } else {
            $u = Get-DirUsage -Path $t.Path -SkipRecentHours $t.SkipRecentHours -Cutoff $cutoff
            $bytes += $u.Bytes
            $files += $u.Files
        }
    }

    $report += [pscustomobject]@{
        Name         = $cat.name
        Label        = $cat.label
        Level        = [int]$cat.level
        NeedAdmin    = [bool]$cat.requiresAdmin
        KeepHours    = $keep
        Targets      = $targets
        Bytes        = $bytes
        Files        = $files
        Freed        = 0
        DeletedItems = 0
        Errors       = 0
    }
}

Write-Head 'Junk categories'
$report | Sort-Object Bytes -Descending |
    Format-Table @{n='Category';e={$_.Name}}, @{n='Size';e={Format-Size $_.Bytes}}, @{n='Files';e={$_.Files}}, @{n='Keep<hrs';e={$_.KeepHours}}, @{n='Admin';e={$_.NeedAdmin}} -AutoSize |
    Out-String -Width 120 | Write-Host

$totalBytes = ($report | Measure-Object -Property Bytes -Sum).Sum
Write-Host ("Reclaimable (safe categories): {0}  in {1} files" -f (Format-Size $totalBytes), (($report | Measure-Object -Property Files -Sum).Sum)) -ForegroundColor Yellow

if ($IncludeRecycleBin) {
    $rb = Get-DirUsage -Path 'C:\$Recycle.Bin'
    Write-Host ("Recycle Bin: {0}  (will be emptied on Clean)" -f (Format-Size $rb.Bytes)) -ForegroundColor Yellow
}

if ($Mode -eq 'Scan') {
    Write-Host ''
    Write-Host 'Scan only - nothing deleted. Run with -Mode Clean to reclaim.' -ForegroundColor Green
} else {
    Write-Head 'Cleaning'
    foreach ($item in ($report | Sort-Object Bytes -Descending)) {
        if ($item.Bytes -le 0) { continue }
        Write-Host ("-> {0} ({1})" -f $item.Name, (Format-Size $item.Bytes)) -ForegroundColor Cyan
        $cutoff = (Get-Date).AddHours(-1 * $item.KeepHours)

        foreach ($t in $item.Targets) {
            try {
                if ($t.Kind -eq 'file') {
                    $fi = Get-Item -LiteralPath $t.Path -Force -ErrorAction SilentlyContinue
                    if ($fi) {
                        Remove-Item -LiteralPath $t.Path -Force -ErrorAction Stop
                        $item.Freed += $fi.Length
                        $item.DeletedItems++
                    }
                } else {
                    $children = @(Get-ChildItem -LiteralPath $t.Path -Force -ErrorAction SilentlyContinue)
                    foreach ($c in $children) {
                        if ($item.KeepHours -gt 0 -and $c.LastWriteTime -gt $cutoff) { continue }
                        try {
                            $before = if ($c.PSIsContainer) { (Get-DirUsage -Path $c.FullName).Bytes } else { $c.Length }
                            Remove-Item -LiteralPath $c.FullName -Recurse -Force -ErrorAction Stop
                            $item.Freed += $before
                            $item.DeletedItems++
                        } catch { $item.Errors++ }
                    }
                }
            } catch { $item.Errors++ }
        }
        Write-Host ("   freed {0}  items={1}  locked/skipped={2}" -f (Format-Size $item.Freed), $item.DeletedItems, $item.Errors) -ForegroundColor DarkGray
    }

    if ($IncludeRecycleBin) {
        try {
            Clear-RecycleBin -Force -ErrorAction Stop
            Write-Host '   Recycle Bin emptied' -ForegroundColor DarkGray
        } catch { Write-Host ("   Recycle Bin: {0}" -f $_.Exception.Message) -ForegroundColor DarkYellow }
    }
}

# ---------------------------------------------------------------- after

$freeAfter = 0
foreach ($d in (Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue)) {
    if ($d.Name -eq 'C' -and $null -ne $d.Free) { $freeAfter = [math]::Round($d.Free / 1GB, 2) }
}
$delta = [math]::Round(($freeAfter - $freeBefore), 2)

Write-Head 'Result'
Write-Host ("C: free  before={0} GB   after={1} GB   delta={2} GB" -f $freeBefore, $freeAfter, $delta) -ForegroundColor Green
if ($freeAfter -lt 10) {
    Write-Host 'Warning: C: free space still below 10 GB. Run -Mode Analyze and review the biggest folders.' -ForegroundColor Yellow
}

# ---------------------------------------------------------------- log

if (-not (Test-Path -LiteralPath $script:LogDir)) { New-Item -ItemType Directory -Path $script:LogDir -Force | Out-Null }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$logFile = Join-Path $script:LogDir ("diskcare-{0}-{1}.json" -f $Mode.ToLower(), $stamp)

$logObject = [pscustomobject]@{
    timestamp   = $script:Started.ToString('s')
    mode        = $Mode
    machine     = $profileInfo.Computer
    user        = $profileInfo.User
    isAdmin     = $profileInfo.IsAdmin
    os          = ("{0} {1}" -f $profileInfo.OSName, $profileInfo.OSVersion)
    freeBeforeGB = $freeBefore
    freeAfterGB  = $freeAfter
    deltaGB      = $delta
    totalReclaimableBytes = $totalBytes
    recycleBinIncluded = [bool]$IncludeRecycleBin
    categories  = @($report | ForEach-Object {
        [pscustomobject]@{
            name    = $_.Name
            label   = $_.Label
            sizeBytes = [double]$_.Bytes
            files   = $_.Files
            freedBytes = [double]$_.Freed
            items   = $_.DeletedItems
            errors  = $_.Errors
            targets = @($_.Targets | ForEach-Object { $_.Path })
        }
    })
}
$logObject | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $logFile -Encoding UTF8
Write-Host ("Log: {0}" -f $logFile) -ForegroundColor DarkGray
