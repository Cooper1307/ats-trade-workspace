<#
.SYNOPSIS
    图片归一：非 jpg/png 内容统一转真 JPG（保底 600x600），名实不符自动归位，真格式跳过。
.DESCRIPTION
    基于 ffmpeg。三态处理：SKIP(真 jpg/png 且扩展名相符) / RENAMED(内容与扩展名不符，改名归位零损失) / CONVERTED(非 jpg/png 内容转真 JPG)。
    - 600 底线：转换后两边均 >=600，不足按比例放大短边顶线（大图不缩小）。
    - 防覆盖：目标重名一律 COLLISION 跳过，原图永不删除。
    - 真 jpg/png 但尺寸不足 600 不动（按"不重复处理"原则，需放大另行指定）。
.PARAMETER Dir
    处理目录。
.EXAMPLE
    .\img_norm.ps1 -Dir "D:\素材\某产品"
#>
param([Parameter(Mandatory = $true)][string]$Dir)
$files = Get-ChildItem -LiteralPath $Dir -File | Where-Object { $_.Extension -match '^\.(jpg|jpeg|png|webp|avif|bmp)$' }
foreach ($f in $files) {
  $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
  $probe = (& ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height -of csv=p=0 -- $f.FullName)
  if (-not $probe) { "UNREADABLE`t$($f.Name)"; continue }
  $p = $probe.Split(',')
  $codecName = $p[0]; $w = [int]$p[1]; $h = [int]$p[2]
  $isJpg = ($bytes[0] -eq 0xFF -and $bytes[1] -eq 0xD8) -or $codecName -eq 'mjpeg'
  $isPng = ($bytes[0] -eq 0x89 -and $bytes[1] -eq 0x50) -or $codecName -eq 'png'
  if ($isJpg -or $isPng) {
    $wantExt = if ($isJpg) { '.jpg' } else { '.png' }
    if ($f.Extension.ToLower() -eq $wantExt) { "SKIP`t$($f.Name)`t${w}x${h}"; continue }
    $newName = $f.BaseName + $wantExt
    $target = Join-Path $f.DirectoryName $newName
    if (Test-Path -LiteralPath $target) { "COLLISION`t$($f.Name)"; continue }
    Rename-Item -LiteralPath $f.FullName -NewName $newName
    "RENAMED`t$($f.Name) -> $newName ($($bytes.Length)B intact)"
    continue
  }
  $dst = [System.IO.Path]::ChangeExtension($f.FullName, '.jpg')
  $srcForEncode = $f.FullName
  $extLower = $f.Extension.ToLower()
  $trueExt = ''
  if ($extLower -eq '.jpg' -or $extLower -eq '.png') {
    $trueExt = if ($codecName -eq 'av1') { '.avif' } elseif ($codecName -match 'vp8|vp9|webp') { '.webp' } else { '.bin' }
    if ($trueExt -eq '.bin') { "UNKNOWN-CODEC`t$($f.Name) ($codecName)"; continue }
    $newSrcName = $f.BaseName + $trueExt
    $newSrc = Join-Path $f.DirectoryName $newSrcName
    if (Test-Path -LiteralPath $newSrc) { "COLLISION-src`t$($f.Name)"; continue }
    Rename-Item -LiteralPath $f.FullName -NewName $newSrcName
    $srcForEncode = $newSrc
    "RENAMED-src`t$($f.Name) -> $newSrcName"
  }
  if (Test-Path -LiteralPath $dst) { "EXISTS`t$([System.IO.Path]::GetFileName($dst)) (skip, already processed)"; continue }
  $vf = 'format=yuvj444p'
  if ($w -lt 600 -or $h -lt 600) {
    $factor = [math]::Max(600.0/$w, 600.0/$h)
    $tw = [int][math]::Ceiling($w*$factor); $th = [int][math]::Ceiling($h*$factor)
    $vf = "scale=${tw}:${th},format=yuvj444p"
  }
  & ffmpeg -y -v error -i $srcForEncode -vf $vf -codec:v mjpeg -q:v 2 -huffman optimal -frames:v 1 -update 1 $dst
  if ($LASTEXITCODE -eq 0) { $kb = [math]::Round((Get-Item -LiteralPath $dst).Length/1KB); "CONVERTED`t$([System.IO.Path]::GetFileName($dst))`t${w}x${h}$trueExt -> $kb KB" } else { "FAIL`t$($f.Name)" }
}