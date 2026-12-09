/**
 * Diagnóstico da faca na mão (3ª pessoa): compara o ajuste salvo com
 * deslocamento zero e mostra onde o modelo cai em relação à palma.
 *
 * Uso: node tools/cdp_knife_probe.mjs   (CDP_PORT=9272)
 * Saída: renders/favela/knife_probe/*.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9272);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const SKIN = process.env.FAVELA_SKIN || 'soldier';
const TEAM = process.env.FAVELA_TEAM || (SKIN === 'bot' || SKIN === 'thug2' || SKIN === 'urban' ? 'def' : 'att');
const CAM = process.env.KNIFE_CAM || 'behind';
const OUT = path.resolve(process.env.KNIFE_OUT || 'renders/favela/knife_probe');
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', `chrome-knife-${PORT}`);
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=1600,900', '--hide-scrollbars',
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox',
  '--no-first-run', '--no-default-browser-check', `--user-data-dir=${userDir}`, 'about:blank',
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, timeout = 60000, step = 250) {
  const t0 = Date.now(); let last;
  while (Date.now() - t0 < timeout) {
    try { const v = await fn(); if (v) return v; last = v; } catch (e) { last = e.message; }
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
async function js(expression, timeout = 90000) {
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
  source: `try{const L=JSON.parse(localStorage.getItem('shadowops.loadout')||'{}');L.skin='${SKIN}';localStorage.setItem('shadowops.loadout',JSON.stringify(L))}catch{}`,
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
await sleep(2500);

await js(`(() => { const g = window.__game;
  g.pause = () => {}; g.paused = false;
  try { Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => g.renderer.domElement }); } catch {}
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden');
  const p = g.player;
  p.respawn({ x: -22, y: 0, z: 15 }, Math.PI);
  p.health = 100; p.dead = false;
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  g.weapons.switchTo('knife');
  return true; })()`);
await waitFor(() => js(`window.__game.weapons.cur === 'knife' && window.__game.weapons.state === 'ready'`), 30000, 500);
await sleep(600);
await js(`(() => { const g = window.__game; g.paused = true; return true; })()`);

const report = { setup: {}, variants: {} };
const variants = process.env.KNIFE_GRID === '1' ? [
  { id: 'base', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1 } },
  { id: 'wx90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [90, 0, 0] } },
  { id: 'wx-90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [-90, 0, 0] } },
  { id: 'wy90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [0, 90, 0] } },
  { id: 'wy-90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [0, -90, 0] } },
  { id: 'wz90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [0, 0, 90] } },
  { id: 'wz-90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [0, 0, -90] } },
  { id: 'wx90z90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [90, 0, 90] } },
  { id: 'wx-90z-90', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [-90, 0, -90] } },
  { id: 'wx180', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [180, 0, 0] } },
] : [
  { id: 'saved', live: null },
  { id: 'sem_wrist', live: { p: [0, 0, 0], r: [0, 0, 0], curl: 1, wrist: [0, 0, 0] } },
];

for (const v of variants) {
  const info = await js(`(() => { const g = window.__game, p = g.player, h = g.held;
    if (!p.orbit) p.toggleOrbit();
    p.orbitYaw = p.yaw + (${JSON.stringify(CAM)} === 'front' ? 0 : ${JSON.stringify(CAM)} === 'side' ? Math.PI / 2 : Math.PI);
    p.orbitPitch = .06; p.orbitDist = 3.2;
    p.applyLook();
    h.live = ${v.live ? JSON.stringify(v.live) : 'null'};
    h.snap = true;
    for (let i = 0; i < 6; i++) g._updateAvatar?.(.02);
    h.update(true, null, .02);
    g.renderer.render(g.scene, g.camera);
    const palm = h.rh ? h.rh.getWorldPosition(new (g.camera.position.constructor)()) : null;
    const kp = h.cur ? h.cur.getWorldPosition(new (g.camera.position.constructor)()) : null;
    return { weapon: g.weapons.cur, heldId: h.id, hasCur: !!h.cur, visible: !!h.holder.visible,
      palm: palm ? palm.toArray().map(n => +n.toFixed(3)) : null,
      knife: kp ? kp.toArray().map(n => +n.toFixed(3)) : null,
      distPalm: palm && kp ? +palm.distanceTo(kp).toFixed(3) : null,
      live: h.live }; })()`);
  const file = await shot('knife_' + v.id);
  report.variants[v.id] = { info, file };
  console.log(v.id.toUpperCase() + ' ' + JSON.stringify(info));
}
report.setup = await js(`({ skin: window.__game.avatarSkin, team: window.__game.playerTeam })`);
report.errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown' ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text) : e.params.entry.text);
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
console.log('CONSOLE_ERRORS ' + JSON.stringify(report.errors));
ws.close(); chrome.kill();
