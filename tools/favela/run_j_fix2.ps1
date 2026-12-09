# Repescagem da revisao J: refaz feedback (recuo cheio ~0,0165 rad), orbit
# (colisao enquadrada de lado + perto/longe assentados) e o still de voo da
# granada do urban (camera em 3/4, sem parecer colada na parede).
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File tools\favela\run_j_fix2.ps1
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root
$logs = Join-Path (Split-Path $root -Parent) 'jlogs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$statusFile = Join-Path $root 'renders\favela\_j_fix2_status.txt'
function Log([string]$msg) {
  Add-Content -Path $statusFile -Value (('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg)) -Encoding UTF8
}
Set-Content -Path $statusFile -Value '' -Encoding UTF8
Log 'FIX2 START'

$specs = [ordered]@{
  'feedback_J' = @{ script = 'tools/cdp_feedback.mjs'; env = [ordered]@{ CDP_PORT = '9264'; FEEDBACK_OUT = 'renders/favela/feedback_J' } }
  'orbit_J' = @{ script = 'tools/cdp_orbit.mjs'; env = [ordered]@{ CDP_PORT = '9265'; ORBIT_OUT = 'renders/favela/orbit_J' } }
  'throw_urban_J' = @{ script = 'tools/cdp_throw.mjs'; env = [ordered]@{ FAVELA_SKIN = 'urban'; FAVELA_TEAM = 'def'; CDP_PORT = '9262'; THROW_OUT = 'renders/favela/throw_urban_J' } }
}

function Start-Run([string]$name) {
  $spec = $specs[$name]
  foreach ($k in $spec.env.Keys) { Set-Item -Path ("env:" + $k) -Value $spec.env[$k] }
  $out = Join-Path $logs ($name + '_fix2.out.log')
  $err = Join-Path $logs ($name + '_fix2.err.log')
  $p = Start-Process -FilePath 'node' -ArgumentList $spec.script -WorkingDirectory $root -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput $out -RedirectStandardError $err
  Log ('START {0} pid={1}' -f $name, $p.Id)
  return $p
}

Log 'BATCH feedback_J,orbit_J'
$procs = @()
foreach ($n in @('feedback_J', 'orbit_J')) { $procs += Start-Run $n }
foreach ($p in $procs) { Wait-Process -Id $p.Id -ErrorAction SilentlyContinue }
Log ('END feedback_J,orbit_J exit=' + (($procs | ForEach-Object { $_.ExitCode }) -join ','))

Log 'BATCH throw_urban_J'
$p = Start-Run 'throw_urban_J'
Wait-Process -Id $p.Id -ErrorAction SilentlyContinue
Log ('END throw_urban_J exit=' + $p.ExitCode)
Log 'FIX2 DONE'
