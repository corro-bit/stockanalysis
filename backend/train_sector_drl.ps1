param(
  [string]$Profile = "sector11-all",
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [string]$DbPath = "ml\\data_lake_v2.db",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$MaxTickers = 0,
  [switch]$UseMockFundamentals,
  [switch]$OnlyPipeline,
  [switch]$OnlyTrain,
  [switch]$DryRun
)

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$args = @(
  "-m", "ml.train_sector_universe",
  "--profile", $Profile,
  "--start", $Start,
  "--end", $End,
  "--db-path", $DbPath,
  "--timesteps", "$Timesteps",
  "--eval-ratio", "$EvalRatio"
)

if ($MaxTickers -gt 0) {
  $args += @("--max-tickers", "$MaxTickers")
}
if ($UseMockFundamentals) {
  $args += "--use-mock-fundamentals"
}
if ($OnlyPipeline) {
  $args += "--only-pipeline"
}
if ($OnlyTrain) {
  $args += "--only-train"
}
if ($DryRun) {
  $args += "--dry-run"
}

Write-Host "[train_sector_drl] Running: py $($args -join ' ')" -ForegroundColor Cyan
py @args
