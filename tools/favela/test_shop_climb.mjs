/**
 * Teste em jogo (Chrome headless + CDP) da entrada e da escada interna das
 * lojas abertas da Favela V2.
 *
 * Uso:
 *   node tools/favela/test_shop_climb.mjs
 *   SHOP=bar node tools/favela/test_shop_climb.mjs
 *
 * Para cada loja: teleporta para a rua em frente, segura KeyW pelo
 * PlayerController real (passo fixo de 1/60 s), exige subir até o andar de
 * cima, continua andando e depois desce de ré (KeyS) até o térreo.
 * Saída: renders/favela/v2_check/shop_climb/<loja>-*.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9247);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const OUT = path.resolve(process.env.OUT || 'renders/favela/v2_check/shop_climb');
mkdirSync(OUT, { recursive: true });

// x,z de partida na rua, yaw 0 = olhando para o norte (-z), piso do térreo
// x = eixo da escada interna de cada loja aberta (conferido nos colliders),
// z na calçada em frente, yaw 0 = olhando para o norte (-z).
// side: tecla que entra no andar de cima, para o lado oposto à parede externa
// onde a escada encosta (bar/farmácia/mercado leste = leste; mercado/padaria =
// oeste). inner: tecla que afasta da parede no térreo, para sair da loja.
const SHOPS = {
  bar:   { name: 'BAR DO ZE (loja_siteA)', x: 2.8, z: 16.4, y: 0.2, side: 'KeyD', back: 'KeyA', inner: 'KeyD' },
  mer:   { name: 'MERCADO DA RUA',         x: -3.6, z: 16.4, y: 0.2, side: 'KeyA', back: 'KeyD', inner: 'KeyA' },
  pad:   { name: 'PADARIA',                x: -25.1, z: 16.4, y: 0.2, side: 'KeyA', back: 'KeyD', inner: 'KeyA' },
  far:   { name: 'FARMACIA',               x: 11.8, z: 16.4, y: 0.2, side: 'KeyD', back: 'KeyA', inner: 'KeyD' },
  mle:   { name: 'MERCADO LESTE',          x: 23.6, z: 16.4, y: 0.2, side: 'KeyD', back: 'KeyA', inner: 'KeyD' }
};
const pick = (process.env.SHOP || '').trim();
const shops = pick ? Object.entries(SHOPS).filter(([k]) => k === pick) : Object.entries(SHOPS);

const userDir = path.join(tmpdir(), 'opencode', `chrome-shop-${PORT}`);
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=1280,720', '--hide-scrollbars',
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
async function js(expression, timeout = 120000) {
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
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: URL });

await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(`!!document.querySelector('#fmPlay') && !document.querySelector('#menu').classList.contains('hidden')`), 300000);
await js(`document.querySelector('[data-pick="competitive"]')?.click(); true`);
await waitFor(() => js(`!!document.querySelector('[data-map="favela"]')`), 10000);
await js(`document.querySelector('[data-map="favela"]').click(); true`);
await sleep(400);
await js(`document.querySelector('#fmPlay').click(); true`);
await waitFor(() => js(`!document.querySelector('#teamPick').classList.contains('hidden')`), 15000);
await js(`document.querySelector('#teamPick [data-team="att"]').click(); true`);
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(2500);

await js(`(() => { const g = window.__game;
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  g.pause = () => {}; g.paused = false;
  try { Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => g.renderer.domElement }); } catch {}
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden');
  g.bots.hurtPlayer = () => {}; g.bots.botShot = () => {};
  for (const b of g.bots?.bots || []) { b.alive = false; b.hp = 1e9; if (b.body?.group) b.body.group.visible = false; }
  g.player.health = 100; g.player.dead = false;
  return { map: g.mapData.name, file: g.assets?._mapFile?.favela, colliders: g.world.boxes.length }; })()`)
  .then(v => console.log('SETUP ' + JSON.stringify(v)));

const report = { url: URL, shops: {} };

for (const [key, sp] of shops) {
  console.log('\n=== ' + key + ' ' + sp.name + ' ===');
  const sim = await js(`(() => {
    const g = window.__game, p = g.player;
    for (const k in p.keys) p.keys[k] = false;
    p.respawn({ x: ${sp.x}, y: ${sp.y}, z: ${sp.z} }, 0);
    p.dead = false; p.health = 100;
    g.paused = false;
    const down = () => {
      // assenta no piso (mesmo passo do jogo)
      for (let i = 0; i < 30 && !p.grounded; i++) p.update(1/60);
      return { y: +p.pos.y.toFixed(2), grounded: p.grounded };
    };
    down();
    const walk = (keyName, frames, every = 30) => {
      for (const k in p.keys) p.keys[k] = false;
      p.keys[keyName] = true;
      const trace = []; let top = p.pos.y, minY = p.pos.y;
      for (let i = 0; i < frames; i++) {
        p.update(1/60);
        top = Math.max(top, p.pos.y); minY = Math.min(minY, p.pos.y);
        if (i % every === 0) trace.push({ f: i, x: +p.pos.x.toFixed(2), y: +p.pos.y.toFixed(2), z: +p.pos.z.toFixed(2), g: p.grounded ? 1 : 0 });
      }
      p.keys[keyName] = false;
      trace.push({ f: frames, x: +p.pos.x.toFixed(2), y: +p.pos.y.toFixed(2), z: +p.pos.z.toFixed(2), g: p.grounded ? 1 : 0 });
      return { key: keyName, frames, from: trace[0], to: trace[trace.length - 1], top: +top.toFixed(2), minY: +minY.toFixed(2), trace };
    };
    const up = walk('KeyW', 600);        // 10 s: entra, atravessa a loja e sobe
    const top = { x: +p.pos.x.toFixed(2), y: +p.pos.y.toFixed(2), z: +p.pos.z.toFixed(2), grounded: p.grounded };
    const side = walk(${JSON.stringify(sp.side)}, 90);   // sai da escada para o andar de cima
    const upper = { x: +p.pos.x.toFixed(2), y: +p.pos.y.toFixed(2), z: +p.pos.z.toFixed(2), grounded: p.grounded };
    const sideBack = walk(${JSON.stringify(sp.back)}, 90);   // volta para cima do vão da escada
    const downW = walk('KeyS', 600);     // desce de ré até o térreo
    const nudge = walk(${JSON.stringify(sp.inner)}, 12);  // afasta da parede/jamb
    const exitW = walk('KeyS', 90);      // sai andando para a calçada
    const back = { x: +p.pos.x.toFixed(2), y: +p.pos.y.toFixed(2), z: +p.pos.z.toFixed(2), grounded: p.grounded };
    return { start: { x: ${sp.x}, y: ${sp.y}, z: ${sp.z} }, up, top, side, upper, sideBack, down: downW, nudge, exit: exitW, back };
  })()`);

  const okUp = sim.top.y >= 2.55 && sim.top.y <= 3.2;
  const okSide = Math.abs(sim.upper.x - sim.top.x) > .8 && Math.abs(sim.upper.y - sim.top.y) < .25;
  const okBack = sim.back.y <= .35 && sim.back.z > 15.3;
  console.log(`SUBIDA  ${okUp ? 'PASS' : 'FAIL'}  topo y=${sim.top.y.toFixed(2)} em z=${sim.top.z.toFixed(2)} (x=${sim.top.x.toFixed(2)})`);
  console.log('  traço W: ' + sim.up.trace.map(t => `(${t.x},${t.y},${t.z})`).join(' '));
  console.log(`ANDAR   ${okSide ? 'PASS' : 'FAIL'}  saiu para x=${sim.upper.x.toFixed(2)} y=${sim.upper.y.toFixed(2)} (topo x=${sim.top.x.toFixed(2)}, ${sim.side.key})`);
  console.log(`DESCIDA ${okBack ? 'PASS' : 'FAIL'}  saiu em (${sim.back.x.toFixed(2)}, ${sim.back.z.toFixed(2)}) y=${sim.back.y.toFixed(2)}`);
  if (!okUp || !okSide || !okBack) console.log('  traço S: ' + sim.down.trace.map(t => `(${t.x},${t.y},${t.z})`).join(' '));
  if (!okSide) console.log('  traço lado: ' + sim.side.trace.map(t => `(${t.x},${t.y},${t.z})`).join(' '));

  // stills: rua em frente, topo da escada (jogador no andar de cima), volta ao térreo
  await js(`(() => { const g = window.__game, p = g.player;
    g.paused = false;
    p.respawn({ x: ${sp.x}, y: ${sp.y}, z: ${sp.z} }, 0); p.applyLook();
    g.renderer.render(g.scene, g.camera); return true; })()`);
  await sleep(500);
  report.shops[key] = { name: sp.name, okUp, okSide, okBack, sim, files: {} };
  report.shops[key].files.rua = await shot(`${key}-1-rua`);
  await js(`(() => { const g = window.__game, p = g.player;
    p.respawn({ x: ${sim.upper.x}, y: ${sim.upper.y}, z: ${sim.upper.z} }, Math.PI / 2); p.applyLook();
    g.renderer.render(g.scene, g.camera); return true; })()`);
  await sleep(500);
  report.shops[key].files.topo = await shot(`${key}-2-topo`);
}

const errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown'
    ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text)
    : e.params.entry.text);
report.errors = errors;
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
console.log('\nCONSOLE_ERRORS ' + JSON.stringify(errors));
console.log('REPORT ' + path.join(OUT, 'report.json'));
ws.close(); chrome.kill();
