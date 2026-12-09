/**
 * Teste de navegador da FAVELA em 1600x900, via Chrome headless + CDP.
 *
 * Uso (na raiz do projeto, com o servidor em http://127.0.0.1:8000):
 *   node tools/cdp_favela.mjs
 *
 * Saída padrão:
 *   renders/favela/views_G/_browser_G.png
 *   renders/favela/views_G/_browser_G.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9223);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const SHOT = process.env.FAVELA_BROWSER_SHOT || path.resolve('renders/favela/views_G/_browser_G.png');
const JSON_OUT = SHOT.replace(/\.png$/i, '.json');
mkdirSync(path.dirname(SHOT), { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', 'chrome-favela-g');
const chrome = spawn(CHROME, [
  '--headless=new',
  `--remote-debugging-port=${PORT}`,
  '--window-size=1600,900',
  '--hide-scrollbars',
  '--use-angle=swiftshader',
  '--enable-unsafe-swiftshader',
  '--disable-gpu-sandbox',
  '--no-first-run',
  '--no-default-browser-check',
  `--user-data-dir=${userDir}`,
  'about:blank',
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, timeout = 30000, step = 250) {
  const t0 = Date.now();
  let last;
  while (Date.now() - t0 < timeout) {
    try { last = await fn(); if (last) return last; } catch (e) { last = e; }
    await sleep(step);
  }
  throw new Error('timeout esperando condição; último=' + String(last));
}

let page;
try {
  page = await waitFor(async () => {
    const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
    const list = await r.json();
    return list.find(t => t.type === 'page');
  }, 20000);
} catch (e) {
  chrome.kill();
  throw e;
}

const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0;
const pending = new Map();
const events = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const p = pending.get(m.id); pending.delete(m.id);
    if (m.error) p.rej(new Error(JSON.stringify(m.error)));
    else p.res(m.result);
  } else if (m.method) events.push(m);
};
function send(method, params = {}) {
  return new Promise((res, rej) => {
    const id = ++seq; pending.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params }));
  });
}
async function js(expression, timeout = 30000) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout });
  if (r.exceptionDetails) throw new Error('JS: ' + (r.exceptionDetails.text || '') + ' ' + (r.exceptionDetails.exception?.description || ''));
  return r.result?.value;
}

await send('Page.enable');
await send('Runtime.enable');
await send('Log.enable');
await send('Network.enable');
if (process.env.FAVELA_SKIN) {   // skin do jogador antes do jogo carregar (localStorage)
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: `try{const L=JSON.parse(localStorage.getItem('shadowops.loadout')||'{}');L.skin=${JSON.stringify(process.env.FAVELA_SKIN)};localStorage.setItem('shadowops.loadout',JSON.stringify(L))}catch{}`,
  });
}
try { await send('Page.bringToFront'); } catch {}
try { await send('Emulation.setFocusEmulationEnabled', { enabled: true }); } catch {}
await send('Emulation.setDeviceMetricsOverride', {
  width: 1600, height: 900, deviceScaleFactor: 1, mobile: false,
});
await send('Page.navigate', { url: URL });

await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(`!!document.querySelector('#fmPlay') && !document.querySelector('#menu').classList.contains('hidden')`), 180000);
await js(`document.querySelector('[data-pick="competitive"]').click(); true`);
await waitFor(() => js(`!!document.querySelector('[data-map="favela"]')`), 10000);
await js(`document.querySelector('[data-map="favela"]').click(); true`);
await sleep(400);
await js(`document.querySelector('#fmPlay').click(); true`);
await waitFor(() => js(`!document.querySelector('#teamPick').classList.contains('hidden')`), 15000);
await js(`document.querySelector('#teamPick [data-team="${process.env.FAVELA_TEAM || 'att'}"]').click(); true`);

// O GLB da Favela (40 MB) carrega só agora; pode demorar.
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(5000);

// pointer lock costuma ser negado no headless; força o jogo a não ficar pausado.
await js(`(() => {
  const g = window.__game;
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  g.pause = () => {};   // headless sem pointer lock: impede o jogo de re-pausar
  g.paused = false;
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden');
  return true;
})()`);
await sleep(2500);

// câmera de inspeção: teleporta o jogador para 3 m na frente de um bot da skin pedida e mira nele
if (process.env.FAVELA_LOOKAT) {
  const look = await js(`(() => {
    const g = window.__game, skin = ${JSON.stringify(process.env.FAVELA_LOOKAT)};
    const bs = (g.bots?.bots || []).filter(b => b.alive && b.skin === skin);
    for (const b of bs) {
      for (let i = 0; i < 12; i++) {
        const a = i * Math.PI / 6, px = b.pos.x + Math.cos(a) * 3, pz = b.pos.z + Math.sin(a) * 3;
        if (!g.nav.walkable(px, pz)) continue;
        g.player.pos.set(px, b.pos.y + .1, pz);
        g.player.yaw = Math.atan2(-(b.pos.x - px), -(b.pos.z - pz));
        g.player.pitch = 0;
        g.player.health = 100;
        window.__lookBot = b;
        return { skin: b.skin, team: b.team, slot: b.slot, bot: [+b.pos.x.toFixed(1), +b.pos.z.toFixed(1)] };
      }
    }
    return null;
  })()`);
  console.log('LOOKAT ' + JSON.stringify(look));
  await sleep(700);
  await js(`(() => { const g = window.__game, b = window.__lookBot; if (!b) return false;
    const px = g.player.pos.x, pz = g.player.pos.z;
    g.player.yaw = Math.atan2(-(b.pos.x - px), -(b.pos.z - pz)); g.player.pitch = 0; return true; })()`);
  await sleep(300);
}

const metrics = await js(`(() => {
  const g = window.__game, p = g.player, c = g.renderer.domElement;
  const gl = g.renderer.getContext();
  return {
    mode: g.mode, map: g.mapData?.name, running: g.running, paused: g.paused,
    pos: { x: +p.pos.x.toFixed(2), y: +p.pos.y.toFixed(2), z: +p.pos.z.toFixed(2) },
    health: p.health, tris: g.renderer.info.render.triangles,
    draws: g.renderer.info.render.calls,
    canvas: { w: c.width, h: c.height },
    viewport: { w: innerWidth, h: innerHeight }, dpr: devicePixelRatio,
    gl: gl.getParameter(gl.VERSION),
  };
})()`);

let probe = null;
if (process.env.FAVELA_PROBE) {
  probe = await js(process.env.FAVELA_PROBE);
  console.log('PROBE ' + JSON.stringify(probe, null, 2));
}

const shot = await send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
writeFileSync(SHOT, Buffer.from(shot.data, 'base64'));

const consoleErrors = events
  .filter(e => e.method === 'Runtime.exceptionThrown'
    || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown'
    ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text || 'exception')
    : e.params.entry.text);

const failedRequests = events
  .filter(e => e.method === 'Network.responseReceived' && e.params.response.status >= 400)
  .map(e => ({ status: e.params.response.status, url: e.params.response.url, type: e.params.type }));

const report = { at: new Date().toISOString(), url: URL, shot: SHOT, metrics, consoleErrors, failedRequests };
if (probe) report.probe = probe;
writeFileSync(JSON_OUT, JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));

ws.close();
chrome.kill();
