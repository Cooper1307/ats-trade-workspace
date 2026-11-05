$base = "D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化"
$jobs = @(
  @{ dir = "$base\08_pepsen供应商商品_1040636532392\02_素材\URL原图_20261104"; urls = @(
      "H83a3b491ad0f4e7ab1a593dbeb18a47dc.png","H1269ea85efc54fd486f1f8940ae27568Y.png","Had272599574640bca00e3c1bf1d7c53aQ.png",
      "H1352598306164f489cc8636366eaefcaF.png","Hc053881bf7664161a17332f93cee473fQ.png",
      "He541d6642f464d1d92ec27905b303da7q.png","Hc2f4955b19594cf5abef08cfe086cfecX.png","H0825ad97064941fa9eaef475e021cd09x.png") },
  @{ dir = "$base\09_pepsen供应商商品_1040084399376\02_素材\URL原图_20261104"; urls = @(
      "H14072b2fb8a94995bb70eae76bc40763v.jpg","Hda307a7a52a748cc94a6e10ed8169249v.jpg","H7cee0eb26c574fcb9d16b690fadfca98j.jpg",
      "Hfb9b50a82e1148d5ab3522fcc23705efM.jpg","Hc129263b4e5e414b92acfe34aeca5a1bh.jpg",
      "H19392f322c68438b9a39f3ba4814f42bR.jpg","He4f5f696d3c94824a9d7488484cc587ec.jpg") },
  @{ dir = "$base\06_pepsen供应商商品_1062634423847\02_素材\重绘净图_20261104"; hosts = "sc02"; urls = @(
      "A2edf195841eb4fc0bcc32b7766bcde85w.png","A735a16af59124ff3bef13afc1fdf8728W.png","A60920f069d704b10b52e6f41f425d73cq.png") }
)
New-Item -ItemType Directory -Path $jobs[0].dir -Force | Out-Null; foreach ($j in $jobs) {
  New-Item -ItemType Directory -Path $j.dir -Force | Out-Null
  $h = if ($j.hosts) { $j.hosts } else { "sc04" }
  foreach ($u in $j.urls) {
    try { Invoke-WebRequest -Uri "https://$h.alicdn.com/kf/$u" -OutFile (Join-Path $j.dir $u) -UseBasicParsing -ErrorAction Stop }
    catch { Write-Output ("FAIL " + $u + " " + $_.Exception.Message.Substring(0,60)) }
  }
  $n = (Get-ChildItem $j.dir -File | Measure-Object).Count
  $ok = (Get-ChildItem $j.dir -File | Where-Object { $_.Length -gt 10000 } | Measure-Object).Count
  Write-Output ($j.dir + "  files=" + $n + " valid=" + $ok)
}
