# Orquestrador das evidencias da revisao J.
# Roda em processo separado (WMI) para sobreviver a reinicios do harness.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File tools\favela\run_j_evidence.ps1
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root
$logs = Join-Path (Split-Path $root -Parent) 'jlogs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null

$statusFile = Join-Path $root 'renders\favela\_j_evidence_status.txt'
function Log([string]$msg) {
  $line = ('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg)
  Add-Content -Path $statusFile -Value $line -Encoding UTF8
}
Set-Content -Path $statusFile -Value '' -Encoding UTF8
Log 'ORCHESTRATOR START'

function Test-Server {
  try {
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/' -UseBasicParsing -TimeoutSec 3
    return ($r.StatusCode -eq 200)
  } catch { return $false }
}
if (-not (Test-Server)) {
  Log 'SERVER starting'
  Start-Process -FilePath 'python' -ArgumentList 'tools/server.py','8000' -WorkingDirectory $root -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $logs 'server.out.log') -RedirectStandardError (Join-Path $logs 'server.err.log') | Out-Null
  for ($i = 0; $i -lt 60 -and -not (Test-Server); $i++) { Start-Sleep -Milliseconds 500 }
}
if (Test-Server) { Log 'SERVER ok' } else { Log 'SERVER FAILED'; exit 1 }

$specs = [ordered]@{
  'anim_soldier4' = @{ script = 'tools/cdp_anim.mjs'; report = 'renders/favela/anim_J/soldier/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'soldier'; FAVELA_TEAM = 'att'; CDP_PORT = '9241'; ANIM_OUT = 'renders/favela/anim_J/soldier' } }
  'anim_military4' = @{ script = 'tools/cdp_anim.mjs'; report = 'renders/favela/anim_J/military/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'military'; FAVELA_TEAM = 'att'; CDP_PORT = '9242'; ANIM_OUT = 'renders/favela/anim_J/military' } }
  'anim_thug2' = @{ script = 'tools/cdp_anim.mjs'; report = 'renders/favela/anim_J/thug2/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'thug2'; FAVELA_TEAM = 'def'; CDP_PORT = '9243'; ANIM_OUT = 'renders/favela/anim_J/thug2' } }
  'anim_urban' = @{ script = 'tools/cdp_anim.mjs'; report = 'renders/favela/anim_J/urban/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'urban'; FAVELA_TEAM = 'def'; CDP_PORT = '9244'; ANIM_OUT = 'renders/favela/anim_J/urban' } }
  'anim_bot' = @{ script = 'tools/cdp_anim.mjs'; report = 'renders/favela/anim_J/bot/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'bot'; FAVELA_TEAM = 'def'; CDP_PORT = '9245'; ANIM_OUT = 'renders/favela/anim_J/bot' } }
  'chars_J' = @{ script = 'tools/cdp_chars.mjs'; report = 'renders/favela/chars_J/report.json';
    env = [ordered]@{ CDP_PORT = '9251'; CHARS_OUT = 'renders/favela/chars_J' } }
  'throw_J' = @{ script = 'tools/cdp_throw.mjs'; report = 'renders/favela/throw_J/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'soldier'; FAVELA_TEAM = 'att'; CDP_PORT = '9261'; THROW_OUT = 'renders/favela/throw_J' } }
  'throw_urban_J' = @{ script = 'tools/cdp_throw.mjs'; report = 'renders/favela/throw_urban_J/report.json';
    env = [ordered]@{ FAVELA_SKIN = 'urban'; FAVELA_TEAM = 'def'; CDP_PORT = '9262'; THROW_OUT = 'renders/favela/throw_urban_J' } }
  'grenade_J' = @{ script = 'tools/cdp_grenade.mjs'; report = 'renders/favela/grenade_J/report.json';
    env = [ordered]@{ CDP_PORT = '9263'; GRENADE_OUT = 'renders/favela/grenade_J' } }
  'feedback_J' = @{ script = 'tools/cdp_feedback.mjs'; report = 'renders/favela/feedback_J/report.json';
    env = [ordered]@{ CDP_PORT = '9264'; FEEDBACK_OUT = 'renders/favela/feedback_J' } }
  'orbit_J' = @{ script = 'tools/cdp_orbit.mjs'; report = 'renders/favela/orbit_J/report.json';
    env = [ordered]@{ CDP_PORT = '9265'; ORBIT_OUT = 'renders/favela/orbit_J' } }
}

function Start-Run([string]$name) {
  $spec = $specs[$name]
  foreach ($k in $spec.env.Keys) { Set-Item -Path ("env:" + $k) -Value $spec.env[$k] }
  $out = Join-Path $logs ($name + '.out.log')
  $err = Join-Path $logs ($name + '.err.log')
  $p = Start-Process -FilePath 'node' -ArgumentList $spec.script -WorkingDirectory $root -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput $out -RedirectStandardError $err
  Log ('START {0} pid={1}' -f $name, $p.Id)
  return $p
}

function Test-Report($spec, $t0) {
  $f = Join-Path $root $spec.report
  if (-not (Test-Path $f)) { return $false }
  return ((Get-Item $f).LastWriteTime -gt $t0)
}

function Run-Name([string]$name) {
  for ($attempt = 1; $attempt -le 2; $attempt++) {
    $t0 = Get-Date
    try {
      $p = Start-Run $name
    } catch {
      Log ('SPAWN FAIL {0}: {1}' -f $name, $_.Exception.Message)
      Start-Sleep -Seconds 5
      continue
    }
    Wait-Process -Id $p.Id -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 800
    $exit = $p.ExitCode
    $ok = Test-Report $specs[$name] $t0
    Log ('END {0} attempt={1} exit={2} report={3}' -f $name, $attempt, $exit, $ok)
    if ($ok) { return $true }
    Log ('RETRY {0} in 5s' -f $name)
    Start-Sleep -Seconds 5
  }
  Log ('GAVE UP {0}' -f $name)
  return $false
}

function Run-Batch([string[]]$names) {
  Log ('BATCH ' + ($names -join ','))
  $procs = @()
  foreach ($n in $names) {
    $t0 = Get-Date
    try {
      $p = Start-Run $n
      $procs += [pscustomobject]@{ name = $n; proc = $p; t0 = $t0 }
    } catch {
      Log ('SPAWN FAIL {0}: {1}' -f $n, $_.Exception.Message)
    }
  }
  foreach ($j in $procs) { Wait-Process -Id $j.proc.Id -ErrorAction SilentlyContinue }
  Start-Sleep -Milliseconds 800
  foreach ($j in $procs) {
    $ok = Test-Report $specs[$j.name] $j.t0
    Log ('END {0} exit={1} report={2}' -f $j.name, $j.proc.ExitCode, $ok)
    if (-not $ok) {
      Log ('RETRY {0} alone' -f $j.name)
      Start-Sleep -Seconds 5
      Run-Name $j.name | Out-Null
    }
  }
}

try {
  Run-Batch @('anim_soldier4', 'anim_military4')
  Run-Batch @('anim_thug2', 'anim_urban')
  Run-Batch @('anim_bot')
  Run-Batch @('chars_J', 'throw_J')
  Run-Batch @('throw_urban_J', 'grenade_J')
  Run-Batch @('feedback_J', 'orbit_J')
  Log 'ORCHESTRATOR DONE'
} catch {
  Log ('ORCHESTRATOR ERROR ' + $_.Exception.Message)
}
