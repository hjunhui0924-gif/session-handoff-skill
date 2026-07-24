param(
  [Parameter(Mandatory = $true)][string]$TaskDirectory,
  [Parameter(Mandatory = $true)][string]$CandidateFile,
  [ValidateRange(0, 100)][int]$Retain = 2,
  [switch]$WhatIf
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonScript = Join-Path $scriptDir 'update_handoff.py'
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
  $python = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $python) {
  throw 'Python 3 is required to run update_handoff.ps1.'
}

$arguments = @(
  $pythonScript,
  '--task-directory', $TaskDirectory,
  '--candidate-file', $CandidateFile,
  '--retain', $Retain
)
if ($WhatIf) {
  $arguments += '--dry-run'
}

& $python.Source @arguments
if ($LASTEXITCODE -ne 0) {
  throw "update_handoff.py failed with exit code $LASTEXITCODE"
}

