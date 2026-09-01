param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\data_lake_v2.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,

  [switch]$OnlyUS,
  [switch]$OnlyKR,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ContinueOnError,
  [ValidateSet("all","us1","us2","us3","us4","kr1","kr2")]
  [string]$Shard = "all"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}
if ($DbPath -eq "ml\data_lake_v2.db" -and $Shard -ne "all") {
  $DbPath = "ml\data_lake_v2_$($Shard).db"
}

function Get-TickerFromCsvPath([string]$fullPath) {
  $name = [System.IO.Path]::GetFileNameWithoutExtension($fullPath)
  if ($name.EndsWith("_news")) {
    return $name.Substring(0, $name.Length - 5).ToUpper()
  }
  return $name.ToUpper()
}

function Add-CsvFiles([System.Collections.Generic.List[object]]$acc, [string]$region) {
  $dir = Join-Path "ml\news" $region
  if (-not (Test-Path $dir)) { return }
  $files = Get-ChildItem -Path $dir -Filter "*_news.csv" -File | Sort-Object Name
  foreach ($f in $files) {
    $ticker = Get-TickerFromCsvPath $f.FullName
    $acc.Add([pscustomobject]@{
      region = $region
      ticker = $ticker
      csv = $f.FullName
    })
  }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
if (-not $OnlyKR) { Add-CsvFiles $jobs "us" }
if (-not $OnlyUS) { Add-CsvFiles $jobs "kr" }

if ($jobs.Count -eq 0) {
  throw "No CSV found. Expected files under ml\news\us or ml\news\kr (e.g. AAPL_news.csv)."
}

# Shard filter — split into N contiguous slices (remainder distributed to early shards).
function Get-ArrayShardSlice([object[]]$arr, [int]$numShards, [int]$shardIndex0) {
  $n = $arr.Count
  if ($n -eq 0 -or $numShards -lt 1) { return @() }
  if ($shardIndex0 -lt 0 -or $shardIndex0 -ge $numShards) { throw "shard index out of range: $shardIndex0 (numShards=$numShards)" }
  $base = [int][Math]::Floor($n / [double]$numShards)
  $rem = $n % $numShards
  $start = 0
  for ($i = 0; $i -lt $shardIndex0; $i++) {
    $chunk = if ($i -lt $rem) { $base + 1 } else { $base }
    $start += $chunk
  }
  $take = if ($shardIndex0 -lt $rem) { $base + 1 } else { $base }
  return @($arr | Select-Object -Skip $start -First $take)
}

$jobsArr = @($jobs.ToArray())
$usArr = @($jobsArr | Where-Object { $_.region -eq "us" } | Sort-Object ticker)
$krArr = @($jobsArr | Where-Object { $_.region -eq "kr" } | Sort-Object ticker)
$selected = @()
switch ($Shard) {
  "all" { $selected = @($jobsArr) }
  "us1" { $selected = @(Get-ArrayShardSlice $usArr 4 0) }
  "us2" { $selected = @(Get-ArrayShardSlice $usArr 4 1) }
  "us3" { $selected = @(Get-ArrayShardSlice $usArr 4 2) }
  "us4" { $selected = @(Get-ArrayShardSlice $usArr 4 3) }
  "kr1" { $selected = @(Get-ArrayShardSlice $krArr 2 0) }
  "kr2" { $selected = @(Get-ArrayShardSlice $krArr 2 1) }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
foreach ($j in $selected) { $jobs.Add($j) }

if ($jobs.Count -eq 0) {
  throw "No jobs selected after shard filter. shard=$Shard us_count=$($usArr.Count) kr_count=$($krArr.Count)"
}

Write-Host "[from-csv-v2] shard=$Shard count=$($jobs.Count) start=$Start end=$End db=$DbPath"
Write-Host "[from-csv-v2] steps: data_pipeline (state_daily_v2) -> train_agent (Google batch news extractor removed)"

$ok = 0
$fail = 0
$failedTickers = New-Object System.Collections.ArrayList

foreach ($job in $jobs) {
  Write-Host ""
  Write-Host "=== [$($job.region.ToUpper())] $($job.ticker) ==="
  Write-Host " csv: $($job.csv)"
  try {
    if (-not $SkipPipeline) {
      Write-Host " [1/2] data_pipeline (state_daily_v2) — XGBoost Predictor 학습/OOF 확률 생성 포함"
      $pipeArgs = @(
        "-m","ml.data_pipeline",
        "--ticker",$job.ticker,
        "--start",$Start,
        "--end",$End,
        "--db-path",$DbPath,
        "--state-table","state_daily_v2"
      )
      & py @pipeArgs
    }

    if (-not $SkipTrain) {
      Write-Host " [2/2] train_agent (state_daily_v2) — PPO Executor 학습"
      $trainArgs = @(
        "-m","ml.train_agent",
        "--ticker",$job.ticker,
        "--db-path",$DbPath,
        "--state-table","state_daily_v2",
        "--timesteps","$Timesteps",
        "--eval-ratio","$EvalRatio",
        "--seed","$Seed"
      )
      & py @trainArgs
    }

    $ok += 1
  }
  catch {
    $fail += 1
    [void]$failedTickers.Add("$($job.ticker): $($_.Exception.Message)")
    Write-Host " FAILED: $($_.Exception.Message)"
    if (-not $ContinueOnError) { throw }
  }
}

Write-Host ""
Write-Host "[from-csv-v2] done ok=$ok fail=$fail"
if ($fail -gt 0) {
  Write-Host "[from-csv-v2] failures:"
  foreach ($x in $failedTickers) { Write-Host " - $x" }
}
