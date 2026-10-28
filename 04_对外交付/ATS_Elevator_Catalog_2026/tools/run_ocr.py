import os
import sys
import glob
import base64
import subprocess

ps_script = """
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = [System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select -First 1

function AwaitOperation($winRtOp, $resultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($resultType)
    $netTask = $asTask.Invoke($null, @($winRtOp))
    $netTask.Wait(-1) | Out-Null
    return $netTask.Result
}

[Windows.Globalization.Language,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.Streams.IRandomAccessStreamWithContentType,Windows.Storage.Streams,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.SoftwareBitmap,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrResult,Windows.Foundation.Numerics,ContentType=WindowsRuntime] | Out-Null

$dir = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox\\电梯维保淘宝供应商产品分类参考"
$files = Get-ChildItem -Path $dir | Where-Object { $_.Name -like "*1540*.png" -or $_.Name -like "*154205_1214*.png" } | Sort-Object Name

$lang = [Windows.Globalization.Language]::new("zh-Hans-CN")
$ocr = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
if (-not $ocr) {
    $ocr = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
}

foreach ($f in $files) {
    [Console]::WriteLine("=== FILE: " + $f.Name + " ===")
    try {
        $fileOp = [Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)
        $file = AwaitOperation $fileOp ([Windows.Storage.StorageFile])

        $streamOp = $file.OpenReadAsync()
        $stream = AwaitOperation $streamOp ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])

        $decOp = [Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)
        $decoder = AwaitOperation $decOp ([Windows.Graphics.Imaging.BitmapDecoder])

        $bmpOp = $decoder.GetSoftwareBitmapAsync()
        $bitmap = AwaitOperation $bmpOp ([Windows.Graphics.Imaging.SoftwareBitmap])

        $ocrOp = $ocr.RecognizeAsync($bitmap)
        $res = AwaitOperation $ocrOp ([Windows.Media.Ocr.OcrResult])

        foreach ($line in $res.Lines) {
            [Console]::WriteLine($line.Text)
        }
    } catch {
        [Console]::WriteLine("ERR: " + $_.Exception.ToString())
    }
}
"""

encoded = base64.b64encode(ps_script.encode('utf-16le')).decode('ascii')
res = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded], capture_output=True, text=True, encoding='utf-8', errors='ignore')

with open(r"D:\MyData\projects\01-活跃项目\07_外贸业务\04_对外交付\ATS_Elevator_Catalog_2026\tools\ocr_output.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
    if res.stderr:
        f.write("\nSTDERR:\n" + res.stderr)

print("Done. Output length:", len(res.stdout))
