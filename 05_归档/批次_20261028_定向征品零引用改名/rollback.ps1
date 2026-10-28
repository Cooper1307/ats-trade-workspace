# 回滚脚本 · 批次_20261028_定向征品零引用改名
# 用法：powershell -ExecutionPolicy Bypass -File rollback.ps1
$base = "d:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材"
$pairs = @(
  @("定向征品202609161538_金属斗充气轮人力手推车-独轮手推车", "定向征品市场热卖金属斗充气轮人力手推车 独轮手推车202609161538"),
  @("定向征品202609161623_振动式金属网带家用振动输送机", "定向征品振动式金属网带家用振动输送机市场热卖202609161623"),
  @("定向征品202609151027_氢燃料电动叉车", "定向征品excel202609151027-9485808-氢燃料电动叉车"),
)
foreach($p in $pairs){
  $src = Join-Path $base $p[0]; $dst = Join-Path $base $p[1]
  if(Test-Path -LiteralPath $src){
    if(Test-Path -LiteralPath $dst){ Write-Host "SKIP 目标已存在 $($p[1])" }
    else { Rename-Item -LiteralPath $src -NewName $p[1]; Write-Host "OK rollback $($p[1])" }
  } else { Write-Host "MISS $($p[0])" }
}
