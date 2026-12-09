/**
 * Mede FPS real da Favela (GPU do sistema vs SwiftShader) e identifica o renderer.
 * Uso:
 *   node tools/bench_fps.mjs                 # GPU (ANGLE D3D11)
 *   $env:BENCH_MODE='sw'; node tools/bench_fps.mjs   # software (referência)
 * Saída: renders/favela/bench_<modo>.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9260);
const MODE = process.env.BENCH_MODE || 'hw';
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?bench=' + Date.now());
const OUT = path.resolve('renders/favela');
mkdirSync(OUT, { recursive: true });
const userDir = path.join(tmpdir(), 'opencode', `chrome-bench-${MODE}-${PORT}`);
const flags = [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=1600,900', '--hide-scrollbars',
  '--no-first-run', '--no-default-browser-check', `--user-data-dir=${userDir}`, 'about:blank',
];
if (MODE === 'sw') flags.push('--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox');
else flags.push('--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-zero-copy');
const chrome = spawn(CHROME, flags, { stdio: 'ignore' });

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
let seq = 0; const pending = new Map();
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); }
};
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
async function js(expression, timeout = 60000) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout });
  if (r.exceptionDetails) throw new Error('JS: ' + (r.exceptionDetails.text || ''));
  return r.result?.value;
}

await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setFocusEmulationEnabled', { enabled: true });
await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: URL });
await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(`!!document.querySelector('#fmPlay') && !document.querySelector('#menu').classList.contains('hidden')`), 180000);
await js(`document.querySelector('[data-pick="competitive"]').click(); true`);
await waitFor(() => js(`!!document.querySelector('[data-map="favela"]')`), 10000);
await js(`document.querySelector('[data-map="favela"]').click(); true`);
await sleep(400);
await js(`document.querySelector('#fmPlay').click(); true`);
await waitFor(() => js(`!document.querySelector('#teamPick').classList.contains('hidden')`), 15000);
await js(`document.querySelector('#teamPick [data-team="att"]').click(); true`);
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(3000);
await js(`(() => { const g = window.__game; g.pause = () => {}; g.paused = false;
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden'); return true; })()`);

const info = await js(`(() => { const g = window.__game, gl = g.renderer.getContext();
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  return { renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
    vendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
    map: g.mapData?.name, skin: g.avatarSkin, drawCalls: g.renderer.info.render.calls,
    triangles: g.renderer.info.render.triangles, pixelRatio: g.renderer.getPixelRatio(),
    size: [g.renderer.domElement.width, g.renderer.domElement.height] }; })()`);
console.log('RENDERER ' + JSON.stringify(info));

const fps = [];
for (let i = 0; i < 20; i++) {
  await sleep(1000);
  fps.push(await js('window.__game.fps'));
}
const avg = fps.reduce((a, b) => a + b, 0) / fps.length;
const out = { mode: MODE, when: new Date().toISOString(), info, fps, min: Math.min(...fps), max: Math.max(...fps), avg: +avg.toFixed(1) };
writeFileSync(path.join(OUT, `bench_${MODE}.json`), JSON.stringify(out, null, 2));
console.log('FPS ' + JSON.stringify({ min: out.min, avg: out.avg, max: out.max, samples: fps.length }));
ws.close(); chrome.kill();
