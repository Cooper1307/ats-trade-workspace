<#
.SYNOPSIS
    批量把图片转成 1:1 正方形（阿里国际站主图规格：1:1 / >640 / <=1000 / <=5M）。

.DESCRIPTION
    基于 ffmpeg（本机已装 chocolatey 版）。
    ★ 原图永不覆盖，一律输出到独立目录（默认 <输入>\主图_1x1_输出）。
    ★ 处理方式为「缩放后补底」，不裁切产品（避免切掉门架顶/轮子）。
    ★ 输入若带透明通道（RGBA，如 Snipaste 截图），自动铺 -Bg 色底压平，避免转 JPG 透明区垫黑。

.PARAMETER In
    输入文件或目录。

.PARAMETER Out
    输出目录。省略则默认 <输入>\主图_1x1_输出。

.PARAMETER Size
    目标边长，默认 1000（阿里建议 <=1000）。

.PARAMETER Bg
    补底颜色，ffmpeg 格式 0xRRGGBB。默认 0xFFFFFF（纯白）。
    原图是米白底时建议传 0xFCFDFB 之类采样值，避免"假白底"色差。

.PARAMETER Format
    输出格式 png 或 jpg。默认 png；要压到 5M 以内可选 jpg。

.PARAMETER NoUpscale
    加此开关：原图短边小于 Size 时不放大（避免照片被拉虚）。

.PARAMETER Enhance
    增强模式：hqdn3d 轻度降噪（仅亮度通道，色彩不动）+ lanczos 缩放 + unsharp 锐化（仅亮度，色度强度 0）。
    适用产品照片放大后的清晰度补偿。带透明通道的输入只加 lanczos，不做降噪/锐化（防 yuv 色度处理给文字截图带来彩边）。

.EXAMPLE
    .\img_1x1.ps1 -In "D:\素材\产品图"
.EXAMPLE
    .\img_1x1.ps1 -In ".\产品图" -Out ".\主图1x1" -Size 1000 -Bg 0xFCFDFB -Format jpg
.EXAMPLE
    .\img_1x1.ps1 -In ".\a.png" -Size 800 -NoUpscale
#>

param(
    [Parameter(Mandatory = $true)][string]$In,
    [string]$Out,
    [int]$Size = 1000,
    [string]$Bg = "0xFFFFFF",
    [ValidateSet("png", "jpg")][string]$Format = "png",
    [switch]$NoUpscale,
    [switch]$Enhance
)

$ErrorActionPreference = 'Stop'

# ---------- 1. 环境检查 ----------
$ff = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ff) { throw "未找到 ffmpeg。请先安装：choco install ffmpeg 或 winget install Gyan.FFmpeg" }
Write-Host "ffmpeg: $($ff.Source)" -ForegroundColor DarkGray

# ---------- 2. 收集输入文件 ----------
$exts = @('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff', '.avif')
if (Test-Path -LiteralPath $In -PathType Container) {
    $files = @(Get-ChildItem -LiteralPath $In -File | Where-Object { $exts -contains $_.Extension.ToLower() })
    $baseDir = $In
} else {
    $files = @(Get-Item -LiteralPath $In)
    $baseDir = Split-Path -LiteralPath $In -Parent
}
if ($files.Count -eq 0) { throw "没有找到可处理的图片：$In" }

# ---------- 3. 输出目录（绝不覆盖原图） ----------
if (-not $Out) { $Out = Join-Path $baseDir "主图_1x1_输出" }
New-Item -ItemType Directory -Force -Path $Out | Out-Null
Write-Host "输出目录: $Out" -ForegroundColor Cyan
Write-Host "待处理: $($files.Count) 个`n" -ForegroundColor Cyan

# ---------- 4. 逐张转换 ----------
$ok = 0; $fail = 0
foreach ($f in $files) {
    $scaleExpr = "scale=$Size`:$Size`:force_original_aspect_ratio=decrease"
    if ($NoUpscale) { $scaleExpr = "scale=w='min($Size,iw)':h='min($Size,ih)':force_original_aspect_ratio=decrease" }
    if ($Enhance) { $scaleExpr += ":flags=lanczos" }
    $vf = "$scaleExpr,pad=$Size`:$Size`:(ow-iw)/2:(oh-ih)/2:color=$Bg"
    # -Enhance：非透明图走「降噪(仅亮度)→lanczos 缩放→锐化(仅亮度)」全链；透明图只用 lanczos（见头注释）
    if ($Enhance) { $vf = "hqdn3d=2:0:6:0,$scaleExpr,unsharp=5:5:1.0:5:5:0.0,pad=$Size`:$Size`:(ow-iw)/2:(oh-ih)/2:color=$Bg" }

    # 带透明通道的图（RGBA/Snipaste 截图等）转 JPG 时透明区会垫黑：
    # 先复制一份铺满不透明 $Bg 底（drawbox t=fill），再把原图叠上去，统一压成不透明。
    $pix = & ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of default=nw=1:nk=1 -- $f.FullName
    $hasAlpha = "$pix" -match 'rgba|bgra|argb|abgr|yuva|gbrap|pal8'

    $dst = Join-Path $Out ($f.BaseName + "_1x1_$Size.$Format")
    try {
        if ($hasAlpha) {
            $fc = "split[bg0][fg];[bg0]drawbox=c=$Bg`:t=fill[bg];[bg][fg]overlay=shortest=1,format=rgb24,$scaleExpr,pad=$Size`:$Size`:(ow-iw)/2:(oh-ih)/2:color=$Bg"
            if ($Format -eq 'jpg') {
                & ffmpeg -y -loglevel error -i $f.FullName -filter_complex $fc -frames:v 1 -update 1 -q:v 2 $dst
            } else {
                & ffmpeg -y -loglevel error -i $f.FullName -filter_complex $fc -frames:v 1 -update 1 $dst
            }
        } elseif ($Format -eq 'jpg') {
            & ffmpeg -y -loglevel error -i $f.FullName -vf $vf -q:v 2 $dst
        } else {
            & ffmpeg -y -loglevel error -i $f.FullName -vf $vf $dst
        }
        if ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $dst)) {
            $kb = [math]::Round((Get-Item -LiteralPath $dst).Length / 1KB)
            $flag = ''
            if ($kb -gt 5120) { $flag = '  [!] 超5M，建议改 -Format jpg' }
            Write-Host "  OK   $($f.Name) -> $([math]::Round($kb))KB$flag"
            $ok++
        } else {
            Write-Host "  FAIL $($f.Name) (ffmpeg exit=$LASTEXITCODE)" -ForegroundColor Red
            $fail++
        }
    } catch {
        Write-Host "  FAIL $($f.Name) : $($_.Exception.Message)" -ForegroundColor Red
        $fail++
    }
}

Write-Host "`n完成：成功 $ok / 失败 $fail   输出 -> $Out" -ForegroundColor Green
Write-Host "原图未被修改。" -ForegroundColor DarkGray
