/**
 * Screenshot/report de uma página de teste via Chrome headless + CDP.
 * Uso: node tools/cdp_shot.mjs "<url>" <saida.png> [--wait=window.__done]
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9224);
const [url, shot = 'renders/_shot.png', ...rest] = process.argv.slice(2);
const waitExpr = (rest.find(x => x.startsWith('--wait=')) || '--wait=window.__done').slice(7);
mkdirSync(path.dirname(shot), { recursive: true });
const userDir = path.join(tmpdir(), 'opencode', 'chrome-glb');
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=1280,800', '--hide-scrollbars',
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
async function js(expression, timeout = 30000) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout });
  if (r.exceptionDetails) throw new Error('JS: ' + (r.exceptionDetails.text || '') + ' ' + (r.exceptionDetails.exception?.description || ''));
  return r.result?.value;
}

await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url });

await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(waitExpr).then(Boolean), 180000, 500);
await sleep(1500);
const report = await js('JSON.stringify(window.__report || null)');
const errors = events.filter(e => e.method === 'Log.entryAdded' && e.params.entry.level === 'error').map(e => e.params.entry.text);
const failed = events.filter(e => e.method === 'Network.loadingFailed').map(e => e.params.errorText + ' ' + (e.params.blockedReason || ''));
const shotRes = await send('Page.captureScreenshot', { format: 'png' });
writeFileSync(shot, Buffer.from(shotRes.data, 'base64'));
console.log('REPORT', report);
console.log('CONSOLE_ERRORS', JSON.stringify(errors));
console.log('FAILED_REQUESTS', JSON.stringify(failed));
console.log('SHOT', shot);
ws.close(); chrome.kill();
