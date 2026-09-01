param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\data_lake.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$OnlyUS,
  [switch]$OnlyKR,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ContinueOnError,
  [ValidateSet("all","us-half1","us-half2","kr-all")]
  [string]$Shard = "all"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}
if ($DbPath -eq "ml\data_lake.db" -and $Shard -ne "all") {
  $DbPath = "ml\data_lake_$($Shard).db"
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

# Shard filter: split US list into first/second half for parallel runs.
# Generic List -> array conversion can fail with @($jobs) in some shells, use ToArray() safely.
$jobsArr = @($jobs.ToArray())
$usArr = @($jobsArr | Where-Object { $_.region -eq "us" } | Sort-Object ticker)
$krArr = @($jobsArr | Where-Object { $_.region -eq "kr" } | Sort-Object ticker)
$usMid = [int][Math]::Ceiling($usArr.Count / 2.0)
$selected = @()
switch ($Shard) {
  "all"      { $selected = @($jobsArr) }
  "us-half1" {
    if ($usMid -gt 0) {
      $selected = @($usArr | Select-Object -First $usMid)
    }
    else {
      $selected = @()
    }
  }
  "us-half2" {
    if ($usArr.Count -gt $usMid) {
      $selected = @($usArr | Select-Object -Skip $usMid)
    }
    else {
      $selected = @()
    }
  }
  "kr-all"   { $selected = @($krArr) }
}

$jobs = New-Object 'System.Collections.Generic.List[object]'
foreach ($j in $selected) { $jobs.Add($j) }

if ($jobs.Count -eq 0) {
  throw "No jobs selected after shard filter. shard=$Shard us_count=$($usArr.Count) kr_count=$($krArr.Count)"
}

Write-Host "[from-csv] shard=$Shard count=$($jobs.Count) start=$Start end=$End db=$DbPath"
Write-Host "[from-csv] steps: data_pipeline -> train_agent (LLM news extraction removed)"

function Add-OptionalArg([System.Collections.Generic.List[string]]$args, [string]$flag, [string]$value) {
  if (-not [string]::IsNullOrWhiteSpace($value)) {
    $args.Add($flag) | Out-Null
    $args.Add($value) | Out-Null
  }
}

$ok = 0
$fail = 0
$failedTickers = New-Object System.Collections.ArrayList

foreach ($job in $jobs) {
  Write-Host ""
  Write-Host "=== [$($job.region.ToUpper())] $($job.ticker) ==="
  Write-Host " csv: $($job.csv)"

  try {
    if (-not $SkipPipeline) {
      Write-Host " [1/2] data_pipeline"
      $pipeArgs = New-Object 'System.Collections.Generic.List[string]'
      @(
        "-m","ml.data_pipeline",
        "--ticker",$job.ticker,
        "--start",$Start,
        "--end",$End,
        "--db-path",$DbPath
      ) | ForEach-Object { $pipeArgs.Add([string]$_) | Out-Null }
      Add-OptionalArg $pipeArgs "--fred-api-key" $env:FRED_API_KEY
      Add-OptionalArg $pipeArgs "--fmp-api-key" $env:FMP_API_KEY
      & py @pipeArgs
    }

    if (-not $SkipTrain) {
      Write-Host " [2/2] train_agent"
      $trainArgs = @(
        "-m","ml.train_agent",
        "--ticker",$job.ticker,
        "--db-path",$DbPath,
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
    if (-not $ContinueOnError) {
      throw
    }
  }
}

Write-Host ""
Write-Host "[from-csv] done ok=$ok fail=$fail"
if ($fail -gt 0) {
  Write-Host "[from-csv] failures:"
  foreach ($x in $failedTickers) { Write-Host " - $x" }
}
