# Reparo das provas de animacao que sairam erradas nos lotes J.
# Refaz, skin por skin e em serie (1 Chrome por vez), as 3 fases de corrida e o
# still da faca. Roda em processo separado via WMI para sobreviver a reinicios.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File tools\favela\run_anim_fix.ps1
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root
$logs = Join-Path (Split-Path $root -Parent) 'jlogs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$statusFile = Join-Path $root 'renders\favela\_anim_fix_status.txt'
function Log([string]$msg) {
  $line = ('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg)
  Add-Content -Path $statusFile -Value $line -Encoding UTF8
}
Set-Content -Path $statusFile -Value '' -Encoding UTF8
Log 'ANIM FIX START'

$runs = @(
  @{ name = 'soldier'; team = 'att'; port = '9241'; out = 'renders/favela/anim_J/soldier' },
  @{ name = 'military'; team = 'att'; port = '9242'; out = 'renders/favela/anim_J/military' },
  @{ name = 'thug2'; team = 'def'; port = '9243'; out = 'renders/favela/anim_J/thug2' },
  @{ name = 'urban'; team = 'def'; port = '9244'; out = 'renders/favela/anim_J/urban' }
)

foreach ($r in $runs) {
  $env:FAVELA_SKIN = $r.name
  $env:FAVELA_TEAM = $r.team
  $env:CDP_PORT = $r.port
  $env:ANIM_OUT = $r.out
  $outLog = Join-Path $logs ('animfix_' + $r.name + '.out.log')
  $errLog = Join-Path $logs ('animfix_' + $r.name + '.err.log')
  Log ('START ' + $r.name)
  $p = Start-Process -FilePath 'node' -ArgumentList 'tools/cdp_anim_fix.mjs' -WorkingDirectory $root -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput $outLog -RedirectStandardError $errLog
  Wait-Process -Id $p.Id -ErrorAction SilentlyContinue
  Start-Sleep -Milliseconds 600
  $ok = $false
  $report = Join-Path $root ($r.out + '/report.json')
  if (Test-Path $report) {
    $j = Get-Content $report -Raw | ConvertFrom-Json
    $ok = [bool]($j.repaired -and $j.runPhases.Count -eq 3 -and $j.shots.'7_knife')
  }
  Log ('END ' + $r.name + ' exit=' + $p.ExitCode + ' ok=' + $ok)
}
Log 'ANIM FIX DONE'
