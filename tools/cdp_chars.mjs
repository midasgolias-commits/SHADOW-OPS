/**
 * Ficha visual dos personagens na Favela (H: "bot fora do set", sem close de
 * rosto/materiais). Carrega o jogo UMA vez, troca a skin do jogador no mesmo
 * palco claro do cdp_anim e fotografa:
 *   - rosto (câmera a ~1,15 m, luz de preenchimento neutra)
 *   - tronco/mãos + arma (a ~1,8 m)
 *   - corpo inteiro + sombra de contato
 *
 * A luz de preenchimento é só da ficha (o sol do mapa continua o mesmo); ela
 * existe para revelar pele/tecido, não para maquiar o mapa.
 *
 * Uso: node tools/cdp_chars.mjs
 * Saída: renders/favela/chars_I/<skin>_*.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9250);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const OUT = path.resolve(process.env.CHARS_OUT || 'renders/favela/chars_I');
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', `chrome-chars-${PORT}`);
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
  source: `try{const L=JSON.parse(localStorage.getItem('shadowops.loadout')||'{}');L.skin='soldier';localStorage.setItem('shadowops.loadout',JSON.stringify(L))}catch{}`,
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
await js(`document.querySelector('#teamPick [data-team="att"]').click(); true`);
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(2500);
await js(`(() => { const g = window.__game;
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  g.pause = () => {}; g.paused = false;
  try { Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => g.renderer.domElement }); } catch {}
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.add('hidden');
  return true; })()`);
await sleep(800);

// Palco único, claro: mesma rua aberta do cdp_anim. O jogador fica de frente
// para +X (yaw -90°); a câmera da ficha vem pela frente, então a luz de
// preenchimento entra pelo lado da câmera.
const stage = await js(`(() => { const g = window.__game, p = g.player;
  p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2);
  p.health = 100; p.dead = false; p.pitch = 0;
  if (p.orbit) p.toggleOrbit();
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  p.applyLook(); g._updateAvatar?.(0);
  g.renderer.render(g.scene, g.camera);
  return { skin: g.avatarSkin, pos: [+p.pos.x.toFixed(2), +p.pos.z.toFixed(2)] }; })()`);
console.log('SETUP ' + JSON.stringify(stage));

const report = { stage, skins: {} };

async function prepareSkin(skin) {
  const info = await js(`(() => { const g = window.__game, p = g.player;
    // remove o avatar/arma anteriores (as texturas são compartilhadas: só sai da cena)
    g.anim?.mixer?.stopAllAction?.();
    g.held?.holder?.removeFromParent?.();
    g.avatar?.removeFromParent?.();
    g.avatar = null;
    // o seletor do competitivo força polícia/bandido pelo time do jogador:
    // para fotografar as 5 skins, troca o time lógico só durante a troca.
    if (g.config?.me) g.config.me.team = ['bot','thug2','urban'].includes(${JSON.stringify(skin)}) ? 'def' : 'att';
    g.loadout.skin = ${JSON.stringify(skin)};
    g._makeAvatar();
    p.applyLook(); g._updateAvatar?.(0); g.avatar.updateMatrixWorld(true);
    g.renderer.render(g.scene, g.camera);
    const head = g._head;
    const h = p.pos.clone(); if (head) head.getWorldPosition(h);
    return { skin: g.avatarSkin, scale: +g.avatar.scale.x.toFixed(3),
      head: [+h.x.toFixed(2), +h.y.toFixed(2), +h.z.toFixed(2)],
      headBone: head?.name || null,
      mats: (() => { const s = new Set(); g.avatar.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) s.add(m.name || m.uuid); }); return s.size; })() }; })()`);
  console.log('SKIN ' + JSON.stringify(info));
  return info;
}

async function frame(name, kind) {
  const info = await js(`(() => { const g = window.__game, p = g.player;
    const a = g.avatar, head = g._head;
    g.paused = true;
    const h = p.pos.clone(); if (head) head.getWorldPosition(h); else h.y += 1.62;
    const ry = a.rotation.y;
    const fwd = p.pos.clone().set(Math.sin(ry), 0, Math.cos(ry));   // modelo olha +z local
    const right = p.pos.clone().set(Math.cos(ry), 0, -Math.sin(ry));
    const cam = p.pos.clone(); const look = p.pos.clone();
    let fov = 30;
    if (${JSON.stringify(kind)} === 'face') {
      cam.copy(h).add(fwd.clone().multiplyScalar(1.12)).add(right.clone().multiplyScalar(.34));
      cam.y = h.y + .015; look.copy(h); look.y = h.y - .035; fov = 26;
    } else if (${JSON.stringify(kind)} === 'torso') {
      const chest = h.clone(); chest.y = h.y - .38;
      cam.copy(chest).add(fwd.clone().multiplyScalar(1.55)).add(right.clone().multiplyScalar(.42));
      cam.y = chest.y + .10; look.copy(chest); fov = 32;
    } else {
      const mid = p.pos.clone(); mid.y += .90;
      cam.copy(mid).add(fwd.clone().multiplyScalar(3.3)).add(right.clone().multiplyScalar(1.15));
      cam.y = 1.22; look.copy(mid); look.y = .78; fov = 40;
    }
    // luz de preenchimento da ficha: clone da direcional do mapa, sem sombra
    if (!g.__fill) {
      const src = g.scene.children.find(o => o.isDirectionalLight);
      if (src) {
        const L = src.clone(); L.castShadow = false; L.intensity = 1.55;
        L.color.setHex(0xfff2e2); L.target.position.set(0, 0, 0);
        g.scene.add(L.target); g.scene.add(L);
        g.__fill = L; g.__fillTarget = L.target;
      }
    }
    if (g.__fill) {
      g.__fill.position.copy(cam).add(fwd.clone().multiplyScalar(1.2));
      g.__fill.position.y += 1.6;
      g.__fillTarget.position.copy(look);
      g.__fillTarget.updateMatrixWorld(true);
    }
    // arma só no corpo inteiro; no rosto/tronco ela cobre o que interessa
    if (g.held?.holder) g.held.holder.visible = (${JSON.stringify(kind)} === 'full');
    const oldFov = g.camera.fov;
    g.camera.position.copy(cam); g.camera.fov = fov; g.camera.updateProjectionMatrix();
    g.camera.lookAt(look); g.camera.updateMatrixWorld(true);
    g.renderer.render(g.scene, g.camera);
    const out = { skin: g.avatarSkin, kind: ${JSON.stringify(kind)},
      cam: [+cam.x.toFixed(2), +cam.y.toFixed(2), +cam.z.toFixed(2)],
      look: [+look.x.toFixed(2), +look.y.toFixed(2), +look.z.toFixed(2)], fov,
      head: [+h.x.toFixed(2), +h.y.toFixed(2), +h.z.toFixed(2)],
      blob: !!g._blob?.visible, blobPos: g._blob ? [+g._blob.position.x.toFixed(2), +g._blob.position.y.toFixed(2), +g._blob.position.z.toFixed(2)] : null,
      weapon: g.weapons.cur, heldVisible: !!g.held?.holder?.visible };
    g.__oldFov ??= oldFov;
    return out; })()`);
  const f = await shot(name);
  console.log(name.toUpperCase() + ' ' + JSON.stringify(info));
  return { info, file: f };
}

const skins = ['soldier', 'military', 'bot', 'thug2', 'urban'];
for (const skin of skins) {
  const prep = await prepareSkin(skin);
  // idle normal antes de fotografar (o respawn deixa a pose em pé)
  await sleep(1200);
  const face = await frame(`${skin}_1_rosto`, 'face');
  const torso = await frame(`${skin}_2_tronco`, 'torso');
  const full = await frame(`${skin}_3_corpo`, 'full');
  report.skins[skin] = { prep, face, torso, full };
  // restaura a câmera/projeção para o próximo skin
  await js(`(() => { const g = window.__game; g.paused = false;
    g.camera.fov = g.__oldFov || 80; g.camera.updateProjectionMatrix(); return true; })()`);
  await sleep(600);
}

const errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown' ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text) : e.params.entry.text);
const failed = events.filter(e => e.method === 'Network.responseReceived' && e.params.response.status >= 400)
  .map(e => ({ status: e.params.response.status, url: e.params.response.url }));
report.errors = errors; report.failed = failed;
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
console.log('CONSOLE_ERRORS ' + JSON.stringify(errors));
console.log('FAILED_REQUESTS ' + JSON.stringify(failed));
ws.close(); chrome.kill();
process.exit(0);
