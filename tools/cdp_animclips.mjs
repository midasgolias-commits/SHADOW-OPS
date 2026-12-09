/**
 * Revisão rápida de clipes de animação num fundo neutro (sem o mapa).
 * Carrega o GLB, toca o clipe e congela em frações da duração para screenshot.
 *
 * Uso: $env:SKIN='soldier'; node tools/cdp_animclips.mjs
 * Saída: renders/anim/<skin>/<clipe>_<n>.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9260);
const SKIN = process.env.SKIN || 'soldier';
const FILE = process.env.FILE || `assets/characters/${SKIN}.glb`;
const CLIPS = process.env.CLIPS || '';
const CLIPS_FILE = process.env.CLIPS_FILE || '';
const AS = process.env.AS || '';
const VIEW = process.env.VIEW || '3q';
const OUT = path.resolve(process.env.ANIM_OUT || `renders/anim/${SKIN}`);
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', `chrome-animclips-${SKIN}-${PORT}`);
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=960,540', '--hide-scrollbars',
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox',
  '--no-first-run', '--no-default-browser-check', `--user-data-dir=${userDir}`, 'about:blank',
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, timeout = 30000, step = 150) {
  const t0 = Date.now(); let last;
  while (Date.now() - t0 < timeout) {
    try { last = await fn(); if (last) return last; } catch (e) { last = e; }
    await sleep(step);
  }
  throw new Error('timeout; último=' + String(last));
}

const page = await waitFor(async () => {
  const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
  return (await r.json()).find(t => t.type === 'page');
}, 20000);
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0; const pending = new Map();
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const p = pending.get(m.id); pending.delete(m.id);
    m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result);
  }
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

await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 960, height: 540, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `http://127.0.0.1:8000/tools/animcheck.html?file=${encodeURIComponent(FILE)}${CLIPS_FILE ? '&clips=' + encodeURIComponent(CLIPS_FILE) : ''}${AS ? '&as=' + encodeURIComponent(AS) : ''}&view=${VIEW}` });
await waitFor(() => js('window.__ready === true'), 90000, 300);

const report = await js('window.__report');
if (report.error) { console.log('ERRO ' + report.error); ws.close(); chrome.kill(); process.exit(1); }
console.log('GLB ' + FILE + ' | altura ' + report.height + ' | ' + report.clips.length + ' clipes');

const PLAN = CLIPS ? CLIPS.split(',').map(s => s.trim()).filter(Boolean).map(s => [s, VIEW, [.15, .3, .45, .6, .75]])
  : [
    ['idle', '3q', [.5]],
    ['run_f', 'side', [.08, .2, .32, .44, .56, .68, .8, .92]],
    ['walk_f', 'side', [.2, .5, .8]],
    ['crouch_idle', '3q', [.5]],
    ['jump', '3q', [.3, .6]],
    ['fire', '3q', [.08, .2, .34, .5]],
    ['reload', '3q', [.15, .4, .65, .9]],
    ['throw', '3q', [.2, .45, .7]],
    ['death', '3q', [.3, .65]],
  ];

const done = {};
for (const [clip, view, marks] of PLAN) {
  if (!report.clips.includes(clip)) { console.log('SKIP ' + clip); continue; }
  const info = await js(`(() => { window.__view(${JSON.stringify(view)}); return window.__play(${JSON.stringify(clip)}, 0); })()`);
  if (!info || info.error) { console.log('SKIP ' + clip + ': ' + JSON.stringify(info)); continue; }
  done[clip] = { ...info, shots: [] };
  console.log('CLIP ' + clip + ' dur ' + info.duration);
  for (let i = 0; i < marks.length; i++) {
    const t = +(info.duration * marks[i]).toFixed(3);
    const st = await js(`window.__seek(${t})`);
    await sleep(60);
    const f = await shot(`${clip}_${String(i).padStart(2, '0')}`);
    done[clip].shots.push({ t, file: f, state: st });
  }
}
report.done = done;
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
console.log('OK ' + Object.keys(done).length + ' clipes em ' + OUT);
ws.close(); chrome.kill();
