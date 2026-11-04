<#
.SYNOPSIS
    把 SVG 矢量图精确渲染成 1000x1000（或指定尺寸）JPG/PNG，用于阿里国际站商品素材出图。

.DESCRIPTION
    基于本机 Chrome / Edge 无头引擎（--headless=new）渲染，矢量数学级精度、零外部生图 API 成本。
    ★ 原 SVG 永不覆盖，一律输出到独立目录。
    ★ 用 HTML 包装 + 固定 CSS 尺寸，避免浏览器把 SVG 按视口缩放导致「底部内容被裁掉」。
    ★ 中文路径防坑：先把 SVG 复制到 ASCII 临时目录再渲染（Chrome 对 file:// 中文 URL 会解析失败）。
    ★ 渲染后校验画布尺寸，不符则用 ffmpeg 精确归一。

.PARAMETER In
    输入 SVG 文件或目录。

.PARAMETER Out
    输出目录。省略则默认 <输入>\svg_渲染输出。

.PARAMETER Size
    输出边长，默认 1000（阿里国际站主图规格）。

.PARAMETER Quality
    JPG 质量，默认 95。

.PARAMETER Format
    输出格式 png 或 jpg。默认 jpg。

.PARAMETER WhiteBg
    输入是 PNG 时用；JPG 输出时透明区自动铺白底（默认开启）。

.EXAMPLE
    .\svg2jpg.ps1 -In "D:\素材\*.svg 所在目录"
.EXAMPLE
    .\svg2jpg.ps1 -In ".\a.svg" -Out ".\finished_assets" -Size 1000 -Quality 95
#>

param(
    [Parameter(Mandatory = $true)][string]$In,
    [string]$Out,
    [int]$Size = 1000,
    [int]$Quality = 95,
    [ValidateSet("png", "jpg")][string]$Format = "jpg"
)

$ErrorActionPreference = 'Stop'

# ---------- 1. 环境检查 ----------
$browser = "C:\Program Files\Google\Chrome\Application\chrome.exe"
if (-not (Test-Path -LiteralPath $browser)) {
    $browser = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
}
if (-not (Test-Path -LiteralPath $browser)) {
    throw "未找到 Chrome 或 Edge。请安装后重试。"
}
$ff = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ff) { throw "未找到 ffmpeg。请先安装：winget install Gyan.FFmpeg" }
Write-Host "browser: $browser" -ForegroundColor DarkGray
Write-Host "ffmpeg : $($ff.Source)" -ForegroundColor DarkGray

# ---------- 2. 收集输入 ----------
if (Test-Path -LiteralPath $In -PathType Container) {
    $files = @(Get-ChildItem -LiteralPath $In -File -Filter *.svg)
    $baseDir = $In
} else {
    $files = @(Get-Item -LiteralPath $In)
    $baseDir = Split-Path -LiteralPath $In -Parent
}
# 排除自定义 SVG 模板
$files = @($files | Where-Object { $_.Extension -eq '.svg' })
if ($files.Count -eq 0) { throw "没有找到 SVG 文件：$In" }

# ---------- 3. 输出目录 ----------
if (-not $Out) { $Out = Join-Path $baseDir "svg_渲染输出" }
New-Item -ItemType Directory -Force -Path $Out | Out-Null
Write-Host "输出目录: $Out" -ForegroundColor Cyan
Write-Host "待渲染: $($files.Count) 个`n" -ForegroundColor Cyan

# ---------- 4. 临时工作区（ASCII 路径，规避中文 URL 问题） ----------
$tmp = Join-Path $env:TEMP ("svg2jpg_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$profile = Join-Path $tmp "profile"
New-Item -ItemType Directory -Force -Path $profile | Out-Null

$jpegQ = [math]::Max(1, [math]::Round((100 - $Quality) * 31 / 100))

$ok = 0; $fail = 0
$idx = 0
foreach ($f in $files) {
    $idx++
    $stem = "src$idx"
    $svgTmp = Join-Path $tmp "$stem.svg"
    $htmlTmp = Join-Path $tmp "$stem.html"
    $pngTmp = Join-Path $tmp "$stem.png"
    $dst = Join-Path $Out ($f.BaseName + ".$Format")

    try {
        Copy-Item -LiteralPath $f.FullName -Destination $svgTmp -Force
        $svgText = [IO.File]::ReadAllText($svgTmp, [Text.Encoding]::UTF8)

        # HTML 包装：固定画布、去边距、禁用滚动，确保 SVG 按 1:1 像素映射
        $html = @"
<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  html,body{margin:0;padding:0;width:${Size}px;height:${Size}px;overflow:hidden;background:#ffffff;}
  body>svg{display:block;width:${Size}px;height:${Size}px;}
</style></head><body>
$svgText
</body></html>
"@
        [IO.File]::WriteAllText($htmlTmp, $html, (New-Object Text.UTF8Encoding($false)))

        $uri = "file:///" + ($htmlTmp -replace '\\', '/')
        if (Test-Path -LiteralPath $pngTmp) { Remove-Item -LiteralPath $pngTmp -Force }

        & $browser --headless=new --disable-gpu --hide-scrollbars --no-first-run `
            --no-default-browser-check --disable-extensions --force-device-scale-factor=1 `
            "--window-size=$Size,$Size" "--user-data-dir=$profile" `
            "--screenshot=$pngTmp" $uri 2>$null | Out-Null

        if (-not (Test-Path -LiteralPath $pngTmp)) { throw "浏览器未能生成截图" }

        # 校验并归一画布尺寸
        $dims = & ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 -- $pngTmp
        $vf = "scale=$Size`:$Size`:flags=lanczos,format=rgb24"
        $enc = if ($Format -eq 'jpg') { @("-frames:v", "1", "-update", "1", "-q:v", "$jpegQ") } else { @("-frames:v", "1", "-update", "1") }
        if ($dims -ne "$Size,$Size") {
            Write-Host "  note 画布 $dims -> 归一到 $Size`x$Size" -ForegroundColor DarkYellow
        }
        & ffmpeg -y -loglevel error -i $pngTmp -vf $vf @enc $dst
        if ($LASTEXITCODE -ne 0) { throw "ffmpeg 转码失败" }

        $kb = [math]::Round((Get-Item -LiteralPath $dst).Length / 1KB)
        Write-Host ("  OK   {0}  ->  {1} KB" -f $f.Name, $kb)
        $ok++
    } catch {
        Write-Host "  FAIL $($f.Name) : $($_.Exception.Message)" -ForegroundColor Red
        $fail++
    }
}

Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "`n完成：成功 $ok / 失败 $fail   输出 -> $Out" -ForegroundColor Green
Write-Host "原 SVG 未被修改。" -ForegroundColor DarkGray
