# Reparo pontual do urban (as fases de corrida sairam sem o avatar e o still
# da faca foi feito antes do golpe procedural). Roda sozinho, depois dos lotes
# grandes, para nao somar um terceiro Chrome na maquina.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File tools\favela\run_urban_fix.ps1
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root
$logs = Join-Path (Split-Path $root -Parent) 'jlogs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$statusFile = Join-Path $root 'renders\favela\_urban_fix_status.txt'
function Log([string]$msg) {
  Add-Content -Path $statusFile -Value (('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg)) -Encoding UTF8
}
Set-Content -Path $statusFile -Value '' -Encoding UTF8
Log 'URBAN FIX START'
$env:FAVELA_SKIN = 'urban'
$env:FAVELA_TEAM = 'def'
$env:CDP_PORT = '9244'
$env:ANIM_OUT = 'renders/favela/anim_J/urban'
$p = Start-Process -FilePath 'node' -ArgumentList 'tools/cdp_anim_fix.mjs' -WorkingDirectory $root -PassThru -WindowStyle Hidden `
  -RedirectStandardOutput (Join-Path $logs 'animfix_urban.out.log') -RedirectStandardError (Join-Path $logs 'animfix_urban.err.log')
Log ('START urban pid=' + $p.Id)
Wait-Process -Id $p.Id -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 600
$report = Join-Path $root 'renders/favela/anim_J/urban/report.json'
$ok = $false
if (Test-Path $report) {
  $j = Get-Content $report -Raw | ConvertFrom-Json
  $ok = [bool]($j.repaired -and $j.runPhases.Count -eq 3 -and $j.shots.'7_knife')
}
Log ('END urban exit=' + $p.ExitCode + ' ok=' + $ok)
Log 'URBAN FIX DONE'
