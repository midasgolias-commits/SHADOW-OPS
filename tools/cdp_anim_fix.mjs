/**
 * Reparo das provas de animação já rodadas: refaz somente as 3 fases do ciclo
 * de corrida e o still da faca, reaproveitando o report.json existente.
 *
 * Motivo: os lotes de soldier/military rodaram com o JS antigo (sem o arco
 * procedural da faca) e os quatro primeiros lotes rodaram com o cdp_anim.mjs
 * antigo, que congelava a fase de corrida sem recolocar o avatar na posição do
 * jogador — os stills 2_run_pose_* saíam com a rua vazia.
 *
 * Uso:
 *   $env:FAVELA_SKIN='soldier'; $env:FAVELA_TEAM='att'; $env:CDP_PORT='9241'
 *   $env:ANIM_OUT='renders/favela/anim_J/soldier'; node tools/cdp_anim_fix.mjs
 */
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9240);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const SKIN = process.env.FAVELA_SKIN || 'bot';
const TEAM = process.env.FAVELA_TEAM || 'def';
const OUT = path.resolve(process.env.ANIM_OUT || `renders/favela/anim/${SKIN}`);
mkdirSync(OUT, { recursive: true });
const REPORT = path.join(OUT, 'report.json');

const userDir = path.join(tmpdir(), 'opencode', `chrome-animfix-${SKIN}-${PORT}`);
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=1600,900', '--hide-scrollbars',
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox',
  '--no-first-run', '--no-default-browser-check', `--user-data-dir=${userDir}`, 'about:blank',
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, timeout = 30000, step = 250) {
  const t0 = Date.now(); let last;
  while (Date.now() - t0 < timeout) {
    try { last = await fn(); if (last) return last; } catch (e) { last = e; }
    await sleep(step);
  }
  throw new Error('timeout; último=' + String(last));
}

let page;
try {
  page = await waitFor(async () => {
    const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
    return (await r.json()).find(t => t.type === 'page');
  }, 20000);
} catch (e) { chrome.kill(); throw e; }

const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0; const pending = new Map(); const events = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const p = pending.get(m.id); pending.delete(m.id);
    m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result);
  } else if (m.method) events.push(m);
};
const send = (method, params = {}) => new Promise((res, rej) => {
  const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params }));
});
async function js(expression, timeout = 60000) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout });
  if (r.exceptionDetails) throw new Error('JS: ' + (r.exceptionDetails.text || '') + ' ' + (r.exceptionDetails.exception?.description || ''));
  return r.result?.value;
}
async function shot(name) {
  const r = await send('Page.captureScreenshot', { format: 'png', fromSurface: true });
  const f = path.join(OUT, name + '.png');
  writeFileSync(f, Buffer.from(r.data, 'base64'));
  return f;
}

await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable');
await send('Emulation.setFocusEmulationEnabled', { enabled: true });
await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
await send('Page.addScriptToEvaluateOnNewDocument', {
  source: `try{const L=JSON.parse(localStorage.getItem('shadowops.loadout')||'{}');L.skin=${JSON.stringify(SKIN)};localStorage.setItem('shadowops.loadout',JSON.stringify(L))}catch{}`,
});
await send('Page.navigate', { url: URL });

await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(`!!document.querySelector('#fmPlay') && !document.querySelector('#menu').classList.contains('hidden')`), 300000);
await js(`document.querySelector('[data-pick="competitive"]').click(); true`);
await waitFor(() => js(`!!document.querySelector('[data-map="favela"]')`), 10000);
await js(`document.querySelector('[data-map="favela"]').click(); true`);
await sleep(400);
await js(`document.querySelector('#fmPlay').click(); true`);
await waitFor(() => js(`!document.querySelector('#teamPick').classList.contains('hidden')`), 15000);
await js(`document.querySelector('#teamPick [data-team="${TEAM}"]').click(); true`);
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(2000);
await js(`(() => { const g = window.__game;
  g.pause = () => {}; g.paused = false;
  try { Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => g.renderer.domElement }); } catch {}
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden'); return true; })()`);
await sleep(500);

const setup = await js(`(() => { const g = window.__game, p = g.player;
  p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2);
  p.health = 100; p.dead = false;
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  if (!p.orbit) p.toggleOrbit();
  p.orbitYaw = 0; p.orbitPitch = .06; p.orbitDist = 4.4;
  p.applyLook();
  return { skin: g.avatarSkin, team: g.playerTeam, pos: [+p.pos.x.toFixed(2), +p.pos.y.toFixed(2), +p.pos.z.toFixed(2)] }; })()`);
console.log('SETUP ' + JSON.stringify(setup));
await waitFor(() => js(`window.__game.player.grounded`), 60000, 500);
await sleep(500);

// 1) fases do ciclo de corrida — mesmo código do cdp_anim.mjs, mas com o
// avatar recolocado em p.pos e a câmera aplicada DEPOIS do reposicionamento.
await js(`window.__game.paused = true; true`);
await js(`(() => { const g = window.__game, p = g.player;
  p.orbitYaw = 0; p.orbitPitch = .06; p.orbitDist = 4.4; p.applyLook();
  g.renderer.render(g.scene, g.camera); return true; })()`);
const report = JSON.parse(readFileSync(REPORT, 'utf8'));
const phaseShots = [];
for (const [i, frac] of [[0, .06], [1, .40], [2, .73]]) {
  const st = await js(`(() => { const g = window.__game, p = g.player;
    let a = g.anim.curName === 'run_f' && g.anim.cur ? g.anim.cur : null;
    if (!a) {
      a = g.anim._act('run_f');
      if (!a) return { erro: 'sem run_f' };
      g.anim.mixer.stopAllAction();
      a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play();
      g.anim.cur = a; g.anim.curName = 'run_f';
    }
    const d = a.getClip().duration;
    // a prova determinística anterior deixa o jogador na pose de repouso;
    // reposiciona o corpo na origem da câmera antes de posar o clipe
    p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2);
    p.orbitYaw = 0; p.orbitPitch = .06; p.orbitDist = 4.4;
    p.speed = 7.22; p.localVel.fwd = 7.22; p.localVel.side = 0;
    g.anim.mixer.stopAllAction();
    a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play();
    a.paused = true; a.time = d * ${frac};
    g.anim.cur = a; g.anim.curName = 'run_f';
    g._updateAvatar(0);
    p.applyLook();
    a.paused = true; a.time = d * ${frac};
    g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
    g.renderer.render(g.scene, g.camera);
    return { cur: g.anim.curName, dur: +d.toFixed(3), t: +a.time.toFixed(3), phase: ${frac},
      pos: [+p.pos.x.toFixed(2), +p.pos.z.toFixed(2)] }; })()`);
  const f = await shot('2_run_pose_' + 'abc'[i]);
  phaseShots.push({ info: st, file: f });
  console.log('RUN_PHASE_' + 'abc'[i].toUpperCase() + ' ' + JSON.stringify(st));
}
report.runPhases = phaseShots;
await js(`(() => { const g = window.__game; if (g.anim.cur) g.anim.cur.paused = false;
  g.player.speed = 0; g.player.localVel.fwd = 0; g.player.localVel.side = 0;
  g.paused = false; return true; })()`);
await sleep(400);

// 2) faca: arco procedural no instante do corte (32% de 0,5 s)
await js(`(() => { const g = window.__game, p = g.player;
  p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2);
  p.health = 100; p.dead = false; p.pitch = 0;
  if (!p.orbit) p.toggleOrbit();
  p.orbitYaw = 0; p.orbitPitch = .06; p.orbitDist = 4.4;
  p.applyLook(); g._updateAvatar?.(0); g.renderer.render(g.scene, g.camera); return true; })()`);
await waitFor(() => js(`window.__game.player.grounded`), 60000, 500);
await js(`window.__game.weapons.switchTo('knife'); true`);
await waitFor(() => js(`window.__game.weapons.cur === 'knife' && window.__game.weapons.state === 'ready'`), 60000, 1000);
await js(`(() => { const w = window.__game.weapons; w.fireDown = true; w.clicked = true; return true; })()`);
for (let i = 0; i < 12; i++) {
  await sleep(1500);
  const st = await js(`(() => { const w = window.__game.weapons; return { swing: !!w.swing, t: +w.t.toFixed(2), state: w.state }; })()`);
  console.log('KNIFE_WAIT ' + i + ' ' + JSON.stringify(st));
  if (st.swing) break;
  await js(`(() => { const w = window.__game.weapons; w.fireDown = true; w.clicked = true; return true; })()`);
}
const knifeInfo = await js(`(() => { const g = window.__game, p = g.player, w = g.weapons;
  g.paused = true; w.meleeT = .32 * .5;
  g._updateAvatar(0); g.renderer.render(g.scene, g.camera);
  return { name: '7_knife', weapon: w.cur, state: w.state, aim: +p.aim.toFixed(2),
    crouch: p.crouch, grounded: p.grounded, speed: +p.speed.toFixed(2), dead: p.dead,
    anim: g.anim.overName || null, animCur: g.anim.curName || null,
    animT: g.anim.over ? +g.anim.over.time.toFixed(2) : null,
    health: p.health, pos: [+p.pos.x.toFixed(2), +p.pos.y.toFixed(2), +p.pos.z.toFixed(2)],
    swing: !!w.swing, t0: w.swing ? +w.swing.t0.toFixed(2) : null }; })()`);
const kf = await shot('7_knife');
report.shots['7_knife'] = { info: knifeInfo, file: kf };
console.log('7_KNIFE ' + JSON.stringify(knifeInfo));

const errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown' ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text) : e.params.entry.text);
report.errors = [...new Set([...(report.errors || []), ...errors])];
report.repaired = '2_run_pose_a/b/c + 7_knife (2026-12-06, pós-correção do avatar e do golpe procedural)';
report.setup = { ...(report.setup || {}), repair: setup };
writeFileSync(REPORT, JSON.stringify(report, null, 2));
console.log('REPAIRED ' + JSON.stringify({ skin: SKIN, runPhases: phaseShots.length, errors }));
ws.close(); chrome.kill();
