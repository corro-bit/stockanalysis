param(
  [string]$Start = "2014-01-01",
  [string]$End = "",
  [int]$Timesteps = 120000,
  [double]$EvalRatio = 0.2,
  [int]$Seed = 42,
  [switch]$SkipLlm,
  [switch]$SkipPipeline,
  [switch]$SkipTrain,
  [switch]$ResumeInterruptedLlm,
  [switch]$KeepPartialResumeTicker
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$scriptPath = Join-Path $PSScriptRoot "train_us_kr_from_csv.ps1"

function Start-ShardWindow([string]$shard, [string]$dbPath, [string]$title) {
  # Use ';' between statements. A bare space + '&' after assignment is a parse error in -Command.
  $argList = New-Object 'System.Collections.Generic.List[string]'
  @(
    "& `"$scriptPath`"",
    "-Shard $shard",
    "-Start `"$Start`"",
    "-End `"$End`"",
    "-DbPath `"$dbPath`"",
    "-Timesteps $Timesteps",
    "-EvalRatio $EvalRatio",
    "-Seed $Seed",
    "-ContinueOnError"
  ) | ForEach-Object { $argList.Add($_) | Out-Null }

  if ($SkipLlm) { $argList.Add("-SkipLlm") | Out-Null }
  if ($SkipPipeline) { $argList.Add("-SkipPipeline") | Out-Null }
  if ($SkipTrain) { $argList.Add("-SkipTrain") | Out-Null }
  if ($ResumeInterruptedLlm) { $argList.Add("-ResumeInterruptedLlm") | Out-Null }
  if ($KeepPartialResumeTicker) { $argList.Add("-KeepPartialResumeTicker") | Out-Null }

  $cmd = "`$Host.UI.RawUI.WindowTitle = `"$title`"; " + ($argList -join " ")

  Start-Process powershell -ArgumentList "-NoExit", "-NoProfile", "-Command", $cmd | Out-Null
}

Write-Host "[launcher] starting 3 parallel windows:"
Write-Host "  1) us-half1"
Write-Host "  2) us-half2"
Write-Host "  3) kr-all"

Start-ShardWindow "us-half1" "ml\data_lake_us_half1.db" "US-H1"
Start-Sleep -Milliseconds 250
Start-ShardWindow "us-half2" "ml\data_lake_us_half2.db" "US-H2"
Start-Sleep -Milliseconds 250
Start-ShardWindow "kr-all" "ml\data_lake_kr_all.db" "KR-ALL"

Write-Host "[launcher] windows launched."

