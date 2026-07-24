param(
  [string]$CodexHome,
  [switch]$DryRun,
  [switch]$Check,
  [switch]$Uninstall
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir '..')
$Source = Join-Path $RepoRoot 'skills\session-handoff'

if (-not $CodexHome) {
  if ($env:CODEX_HOME) {
    $CodexHome = $env:CODEX_HOME
  } else {
    $CodexHome = Join-Path $HOME '.codex'
  }
}

$TargetRoot = Join-Path $CodexHome 'skills'
$Target = Join-Path $TargetRoot 'session-handoff'
$BackupRoot = Join-Path $CodexHome 'skill-backups'
$Backup = Join-Path $BackupRoot ('session-handoff-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))

function Get-TreeFingerprint([string]$Path) {
  if (-not (Test-Path -LiteralPath $Path)) { return $null }
  $rows = Get-ChildItem -LiteralPath $Path -Recurse -File |
    Sort-Object FullName |
    ForEach-Object {
      $relative = $_.FullName.Substring($Path.Length).TrimStart('\', '/')
      $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash
      "$relative`t$hash"
    }
  return ($rows -join "`n")
}

if (-not (Test-Path -LiteralPath (Join-Path $Source 'SKILL.md'))) {
  throw "Skill source is incomplete: $Source"
}

Write-Host "Codex home: $CodexHome"
Write-Host "Target: $Target"

if ($Check) {
  if (-not (Test-Path -LiteralPath $Target)) {
    Write-Host 'Check failed: session-handoff is not installed.'
    exit 1
  }
  if ((Get-TreeFingerprint $Source) -eq (Get-TreeFingerprint $Target)) {
    Write-Host 'Check passed: installed skill matches repository source.'
    exit 0
  }
  Write-Host 'Check failed: installed skill differs from repository source.'
  exit 1
}

if ($Uninstall) {
  if (-not (Test-Path -LiteralPath $Target)) {
    Write-Host 'Nothing to uninstall.'
    exit 0
  }
  if ($DryRun) {
    Write-Host "Dry run: would back up $Target to $Backup, then remove it."
    exit 0
  }
  New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
  Copy-Item -LiteralPath $Target -Destination $Backup -Recurse -Force
  if (-not (Test-Path -LiteralPath (Join-Path $Backup 'SKILL.md'))) {
    throw "Backup verification failed: $Backup"
  }
  Remove-Item -LiteralPath $Target -Recurse -Force
  Write-Host "Uninstalled session-handoff. Backup: $Backup"
  exit 0
}

if ($DryRun) {
  if (Test-Path -LiteralPath $Target) {
    Write-Host "Dry run: would back up $Target to $Backup, then replace it."
  } else {
    Write-Host "Dry run: would install session-handoff to $Target."
  }
  exit 0
}

New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null
if (Test-Path -LiteralPath $Target) {
  New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
  Copy-Item -LiteralPath $Target -Destination $Backup -Recurse -Force
  if (-not (Test-Path -LiteralPath (Join-Path $Backup 'SKILL.md'))) {
    throw "Backup verification failed: $Backup"
  }
  Remove-Item -LiteralPath $Target -Recurse -Force
}

Copy-Item -LiteralPath $Source -Destination $Target -Recurse -Force
if ((Get-TreeFingerprint $Source) -ne (Get-TreeFingerprint $Target)) {
  throw 'Install verification failed: installed files differ from repository source.'
}

Write-Host "Installed session-handoff to: $Target"
if (Test-Path -LiteralPath $Backup) {
  Write-Host "Previous version backed up to: $Backup"
}

