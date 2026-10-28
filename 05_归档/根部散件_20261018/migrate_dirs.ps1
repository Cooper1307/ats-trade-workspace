$ErrorActionPreference = 'SilentlyContinue'

function SizeOf($path) {
    if (-not (Test-Path -LiteralPath $path)) { return -1 }
    $s = 0
    $items = Get-ChildItem -LiteralPath $path -Recurse -Force -File -ErrorAction SilentlyContinue
    if ($items) { $s = ($items | Measure-Object -Property Length -Sum).Sum }
    if (-not $s) { $s = 0 }
    return $s
}

$base = 'D:\CDriveOffload'
if (-not (Test-Path -LiteralPath $base)) { New-Item -ItemType Directory -Path $base -Force | Out-Null }

$pairs = @(
    @{ Src = 'C:\Users\Lenovo\WPSDrive';                                  Dst = "$base\WPSDrive" },
    @{ Src = "$env:APPDATA\Baidu\BaiduNetdisk";                           Dst = "$base\BaiduNetdisk" },
    @{ Src = "$env:LOCALAPPDATA\Quark\User Data";                         Dst = "$base\QuarkUserData" }
)

$freeBefore = (Get-PSDrive C).Free
$out = @()

foreach ($p in $pairs) {
    $src = $p.Src
    $dst = $p.Dst
    $name = Split-Path $src -Leaf
    Write-Output ">>> START $name"

    if (-not (Test-Path -LiteralPath $src)) {
        $out += [pscustomobject]@{ Item = $name; Status = 'SKIP_NOTFOUND'; SrcGB = 0; DstGB = 0 }
        continue
    }
    # already a junction? skip
    $item = Get-Item -LiteralPath $src -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        $out += [pscustomobject]@{ Item = $name; Status = 'SKIP_ALREADY_LINK'; SrcGB = 0; DstGB = 0 }
        continue
    }

    $before = SizeOf $src
    if (-not (Test-Path -LiteralPath $dst)) { New-Item -ItemType Directory -Path $dst -Force | Out-Null }

    robocopy $src $dst /E /COPY:DAT /R:1 /W:1 /XJ /NFL /NDL /NP /NJH /NJS | Out-Null
    $rc = $LASTEXITCODE
    $after = SizeOf $dst

    if ($rc -ge 8 -or $after -lt ($before * 0.995)) {
        $out += [pscustomobject]@{ Item = $name; Status = "COPY_FAIL(rc=$rc)"; SrcGB = [math]::Round($before/1GB,2); DstGB = [math]::Round($after/1GB,2) }
        Write-Output ">>> COPY_FAIL $name rc=$rc before=$before after=$after"
        continue
    }

    cmd /c rd /s /q "$src" | Out-Null
    if (Test-Path -LiteralPath $src) {
        $out += [pscustomobject]@{ Item = $name; Status = 'DELETE_SRC_FAIL'; SrcGB = [math]::Round($before/1GB,2); DstGB = [math]::Round($after/1GB,2) }
        continue
    }

    $mk = cmd /c mklink /J "$src" "$dst" 2>&1
    if (Test-Path -LiteralPath $src) {
        $out += [pscustomobject]@{ Item = $name; Status = 'OK_MOVED_LINKED'; SrcGB = [math]::Round($before/1GB,2); DstGB = [math]::Round($after/1GB,2) }
        Write-Output ">>> OK $name : $($mk -join ' ')"
    } else {
        $out += [pscustomobject]@{ Item = $name; Status = 'LINK_FAIL'; SrcGB = [math]::Round($before/1GB,2); DstGB = [math]::Round($after/1GB,2) }
        Write-Output ">>> LINK_FAIL $name : $($mk -join ' ')"
    }
}

$freeAfter = (Get-PSDrive C).Free
Write-Output '===== RESULT ====='
$out | Format-Table -AutoSize | Out-String -Width 120
Write-Output ("FreeBefore_GB=" + [math]::Round($freeBefore/1GB,2))
Write-Output ("FreeAfter_GB=" + [math]::Round($freeAfter/1GB,2))
Write-Output ("Delta_GB=" + [math]::Round(($freeAfter-$freeBefore)/1GB,2))
