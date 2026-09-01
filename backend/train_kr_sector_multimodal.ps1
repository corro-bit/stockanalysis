param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\data_lake.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$SkipPipeline,
  [switch]$SkipTrain
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$krTickers = @(
  "005930.KS","000660.KS","006400.KS","011070.KS","042700.KS",
  "207940.KS","068270.KS","000100.KS","028300.KQ","302440.KS",
  "105560.KS","055550.KS","086790.KS","138040.KS","032830.KS",
  "005380.KS","000270.KS","012330.KS","008770.KS","035250.KS",
  "097950.KS","033780.KS","051900.KS","271560.KS","282330.KS",
  "096770.KS","010950.KS","078930.KS","267250.KS","017940.KS",
  "329180.KS","012450.KS","028260.KS","034020.KS","011200.KS",
  "005490.KS","051910.KS","010130.KS","011780.KS","086520.KQ",
  "365550.KS","395400.KS","330590.KS","352770.KS","293940.KS",
  "035420.KS","035720.KS","017670.KS","030200.KS","032640.KS",
  "015760.KS","036460.KS","004690.KS","017390.KS","117580.KS"
)

Write-Host "[KR multimodal] tickers=$($krTickers.Count) start=$Start end=$End db=$DbPath"
Write-Host "[KR multimodal] steps: data_pipeline -> train_agent (Finnhub/Ollama news pipeline removed)"

foreach ($ticker in $krTickers) {
  Write-Host ""
  Write-Host "=== $ticker ==="

  if (-not $SkipPipeline) {
    Write-Host " [1/2] data pipeline -> state_daily ($ticker)"
    py -m ml.data_pipeline `
      --ticker $ticker `
      --start $Start `
      --end $End `
      --db-path $DbPath `
      --fred-api-key $env:FRED_API_KEY `
      --fmp-api-key $env:FMP_API_KEY
  }

  if (-not $SkipTrain) {
    Write-Host " [2/2] PPO train -> best_model ($ticker)"
    py -m ml.train_agent `
      --ticker $ticker `
      --db-path $DbPath `
      --timesteps $Timesteps `
      --eval-ratio $EvalRatio `
      --seed $Seed
  }
}

Write-Host ""
Write-Host "[KR multimodal] DONE"
