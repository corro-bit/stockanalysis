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
  [switch]$KeepPartialResumeTicker,
  # Subset of: us1 us2 us3 us4 kr1 kr2. Example: us1/us2 LLM done → -LaunchShards us3,us4,kr1,kr2
  [ValidateSet("us1", "us2", "us3", "us4", "kr1", "kr2")]
  [string[]]$LaunchShards = @("us1", "us2", "us3", "us4", "kr1", "kr2")
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($End)) {
  $End = (Get-Date).ToString("yyyy-MM-dd")
}

$scriptPath = Join-Path $PSScriptRoot "train_us_kr_from_csv_v2.ps1"

function Start-ShardWindow([string]$shard, [string]$dbPath, [string]$title) {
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

  # Use single quotes so titles like KR-ALL-V2 aren't parsed as commands.
  $cmd = "`$Host.UI.RawUI.WindowTitle = '$title'; " + ($argList -join " ")
  Start-Process powershell -WorkingDirectory $PSScriptRoot -ArgumentList "-NoExit", "-NoProfile", "-Command", $cmd | Out-Null
}

$shardWindows = [ordered]@{
  us1 = @{ Db = "ml\data_lake_v2_us1.db"; Title = "US-1-V2" }
  us2 = @{ Db = "ml\data_lake_v2_us2.db"; Title = "US-2-V2" }
  us3 = @{ Db = "ml\data_lake_v2_us3.db"; Title = "US-3-V2" }
  us4 = @{ Db = "ml\data_lake_v2_us4.db"; Title = "US-4-V2" }
  kr1 = @{ Db = "ml\data_lake_v2_kr1.db"; Title = "KR-1-V2" }
  kr2 = @{ Db = "ml\data_lake_v2_kr2.db"; Title = "KR-2-V2" }
}

Write-Host "[launcher-v2] launching $($LaunchShards.Count) window(s): $($LaunchShards -join ', ')"

$first = $true
foreach ($key in $LaunchShards) {
  if (-not $shardWindows.Contains($key)) { throw "Unknown shard key: $key" }
  if (-not $first) { Start-Sleep -Milliseconds 250 }
  $first = $false
  $meta = $shardWindows[$key]
  Start-ShardWindow $key $meta.Db $meta.Title
}

Write-Host "[launcher-v2] windows launched."

