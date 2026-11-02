$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
[Windows.Globalization.Language,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null

$dir = 'D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\电梯维保淘宝供应商产品分类参考'
$files = Get-ChildItem -Path $dir | Where-Object { $_.Name -like '*1540*.png' -or $_.Name -like '*154205_1214*.png' } | Sort-Object Name

$lang = [Windows.Globalization.Language]::new('zh-Hans-CN')
$ocr = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
if (-not $ocr) {
    $ocr = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
}

foreach ($f in $files) {
    Write-Host ('=== FILE: ' + $f.Name + ' ===')
    $file = [Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName).GetAwaiter().GetResult()
    $stream = $file.OpenAsync([Windows.Storage.FileAccessMode]::Read).GetAwaiter().GetResult()
    $decoder = [Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream).GetAwaiter().GetResult()
    $bitmap = $decoder.GetSoftwareBitmapAsync().GetAwaiter().GetResult()
    $res = $ocr.RecognizeAsync($bitmap).GetAwaiter().GetResult()
    foreach ($line in $res.Lines) {
        Write-Host $line.Text
    }
}
