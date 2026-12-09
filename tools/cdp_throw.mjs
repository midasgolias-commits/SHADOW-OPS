/**
 * Teste da ANIMAÇÃO DE ARREMESSO da granada (3ª pessoa, skin bot).
 * Congela a simulação nos quadros do arremesso para conferir o braço e a soltura.
 * Uso: $env:FAVELA_SKIN='bot'; $env:FAVELA_TEAM='def'; node tools/cdp_throw.mjs
 * Saída: renders/favela/throw/*.png + report.json (ou THROW_OUT)
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9228);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const OUT = path.resolve(process.env.THROW_OUT || 'renders/favela/throw');
mkdirSync(OUT, { recursive: true });

const skinTag = process.env.FAVELA_SKIN || 'bot';
const userDir = path.join(tmpdir(), 'opencode', `chrome-throw-${skinTag}-${PORT}`);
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
  writeFileSync(path.join(OUT, name + '.png'), Buffer.from(r.data, 'base64'));
  return path.join(OUT, name + '.png');
}

await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable');
await send('Emulation.setFocusEmulationEnabled', { enabled: true });
await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
if (process.env.FAVELA_SKIN) {
  await send('Page.addScriptToEvaluateOnNewDocument', {
    source: `try{const L=JSON.parse(localStorage.getItem('shadowops.loadout')||'{}');L.skin=${JSON.stringify(process.env.FAVELA_SKIN)};localStorage.setItem('shadowops.loadout',JSON.stringify(L))}catch{}`,
  });
}
await send('Page.navigate', { url: URL });

await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(`!!document.querySelector('#fmPlay') && !document.querySelector('#menu').classList.contains('hidden')`), 300000);
await js(`document.querySelector('[data-pick="competitive"]').click(); true`);
await waitFor(() => js(`!!document.querySelector('[data-map="favela"]')`), 10000);
await js(`document.querySelector('[data-map="favela"]').click(); true`);
await sleep(400);
await js(`document.querySelector('#fmPlay').click(); true`);
await waitFor(() => js(`!document.querySelector('#teamPick').classList.contains('hidden')`), 15000);
await js(`document.querySelector('#teamPick [data-team="${process.env.FAVELA_TEAM || 'def'}"]').click(); true`);
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(2500);
await js(`(() => { const g = window.__game; g.pause = () => {}; g.paused = false;
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden'); return true; })()`);
await sleep(1000);

const setup = await js(`(() => { const g = window.__game, p = g.player;
  // palco claro e fixo (o mesmo do cdp_anim): no spawn do morro o Urban
  // ficava em silhueta no contraluz (H). Aqui a luz bate de frente/lado.
  p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2);
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  p.vel.set(0, 0, 0); p.health = 100; p.dead = false;
  const o = p.pos.clone(); o.y += 1.5;
  let best = { yaw: p.yaw, d: -1 };
  for (let i = 0; i < 16; i++) { const yaw = i * Math.PI / 8;
    const d = g.world.raycast(o, g.camera.position.clone().set(-Math.sin(yaw), 0, -Math.cos(yaw)), 40);
    const dist = d ? d.dist : 40; if (dist > best.d) best = { yaw, d: dist }; }
  p.yaw = best.yaw; p.pitch = 0;
  p.toggleOrbit(); p.orbitYaw = p.yaw + Math.PI / 2; p.orbitPitch = .02; p.orbitDist = 3.4;
  g.nades.equip();
  // luz de preenchimento da evidência (H: urban em silhueta no arremesso).
  // Clone da direcional do mapa, sem sombra, presa ao lado da câmera: revela
  // pele/tecido do Urban sem mexer no sol nem no restante do mapa.
  if (!g.__fill) {
    const src = g.scene.children.find(o => o.isDirectionalLight);
    if (src) {
      // pele/roupa escura (Urban/Thug 2/bot) precisa de mais preenchimento que
      // o camuflado do soldado; o valor é só da evidência, não do mapa.
      const dark = ['urban', 'thug2', 'bot'].includes(g.avatarSkin);
      const L = src.clone(); L.castShadow = false; L.intensity = dark ? 3.2 : 1.2;
      L.color.setHex(dark ? 0xffffff : 0xfff2e2);
      g.scene.add(L.target); g.scene.add(L);
      g.__fill = L; g.__fillTarget = L.target;
    }
  }
  p.applyLook(); g._updateAvatar?.(0);
  if (g.__fill) {
    const c = g.camera.position;
    g.__fill.position.set(c.x, c.y + 1.8, c.z);
    g.__fillTarget.position.set(p.pos.x, p.pos.y + 1.05, p.pos.z);
    g.__fillTarget.updateMatrixWorld(true);
  }
  g.renderer.render(g.scene, g.camera);
  return { skin: g.avatarSkin, team: g.playerTeam, clip: !!g.assets.clips.throw,
    dur: +(g.assets.clips.throw?.duration || 0).toFixed(3),
    tracks: g.assets.clips.throw?.tracks.length || 0,
    skinDur: +(g.anim.clips.throw?.duration || 0).toFixed(3),
    skinTracks: g.anim.clips.throw?.tracks.length || 0,
    up: !!g.anim.up.throw, eq: g.nades.equipped, live: g.nades.live.length,
    open: +best.d.toFixed(1) }; })()`);
console.log('SETUP ' + JSON.stringify(setup));
await sleep(500);
console.log('SHOT ' + await shot('0_pronto'));

async function frameAt(t, name) {
  await waitFor(() => js(`(() => { const g = window.__game, n = g.nades;
    if (n.throwT >= ${t}) { g.paused = true; return true; } return false; })()`), 60000, 15);
  await sleep(180);
  const info = await js(`(() => { const g = window.__game, n = g.nades, p = g.player, e = n.hand.matrixWorld.elements;
    if (g.__fill) {
      const c = g.camera.position;
      g.__fill.position.set(c.x, c.y + 1.8, c.z);
      g.__fillTarget.position.set(p.pos.x, p.pos.y + 1.05, p.pos.z);
      g.__fillTarget.updateMatrixWorld(true);
    }
    g.renderer.render(g.scene, g.camera);
    return { throwT: +n.throwT.toFixed(3), launched: n.launched, live: n.live.length, left: n.left,
      equipped: n.equipped, paused: g.paused, animThrow: g.anim.overName || null,
      animT: g.anim.over ? +g.anim.over.time.toFixed(3) : null,
      handVisible: n.hand.visible, hand: [+e[12].toFixed(2), +e[13].toFixed(2), +e[14].toFixed(2)],
      handToBody: n.hand.visible ? +n.hand.position.distanceTo(g.avatar.position).toFixed(2) : null }; })()`);
  const f = await shot(name);
  console.log(name.toUpperCase() + ' ' + JSON.stringify(info));
  await js(`window.__game.paused = false; true`);
  return { info, f };
}

await js(`(() => { const g = window.__game; g.nades.throw(); return { throwT: g.nades.throwT }; })()`);
const f1 = await frameAt(.18, '1_armando');
const f2 = await frameAt(.38, '2_erguendo');
const f3 = await frameAt(.47, '3_soltura');
const f4 = await frameAt(.66, '4_estendido');
const f5 = await frameAt(.78, '5_follow');
await waitFor(() => js(`window.__game.nades.live.length > 0 || window.__game.nades.launched`), 30000, 50);
const after = await js(`(() => { const g = window.__game, n = g.nades;
  return { throwT: +n.throwT.toFixed(3), launched: n.launched, live: n.live.length, left: n.left,
    equipped: n.equipped, animThrow: g.anim.overName || null }; })()`);
console.log('AFTER ' + JSON.stringify(after));
// H-04: a granada de 13 cm virava um ponto/desaparecia no still. Aqui espera
// ~0,4 s de voo e aproxima a câmera da granada (mesma cena, sem teleporte):
// ela aparece grande o bastante para provar modelo, física e rastro.
await waitFor(() => js(`(() => { const n = window.__game.nades, l = n.live[0];
  if (!l) return false; if (l.t <= 2.08) { window.__game.paused = true; return true; } return false; })()`), 60000, 20);
const fly = await js(`(() => { const g = window.__game, n = g.nades, l = n.live[0];
  if (!l) return { erro: 'sem granada' };
  const p = l.s.p, c0 = g.camera.position.clone(), d = c0.clone().sub(p), dist = d.length();
  if (dist > 1e-3) d.multiplyScalar(1 / dist);
  // desloca a câmera para o lado (~0,9 m): reta atrás, a granada parecia colada
  // na parede do bar; em 3/4 ela fica legível no ar, com o fundo em perspectiva.
  const side = new (p.constructor)(d.z, 0, -d.x);
  if (side.lengthSq() < 1e-6) side.set(1, 0, 0); side.normalize();
  const cam = p.clone().addScaledVector(d, Math.min(2.0, Math.max(1.4, dist))).addScaledVector(side, .9);
  cam.y += .30;
  g.camera.position.copy(cam); g.camera.fov = 36; g.camera.updateProjectionMatrix();
  g.camera.lookAt(p); g.camera.updateMatrixWorld(true);
  g.renderer.render(g.scene, g.camera);
  return { t: +l.t.toFixed(2), p: [+p.x.toFixed(2), +p.y.toFixed(2), +p.z.toFixed(2)],
    v: [+l.s.v.x.toFixed(2), +l.s.v.y.toFixed(2), +l.s.v.z.toFixed(2)],
    cam: [+cam.x.toFixed(2), +cam.y.toFixed(2), +cam.z.toFixed(2)], scale: l.o.scale.x,
    visible: l.o.visible, distCam: +cam.distanceTo(p).toFixed(2) }; })()`);
console.log('IN_FLIGHT ' + JSON.stringify(fly));
console.log('SHOT ' + await shot('5_arremessada'));

const errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown' ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text) : e.params.entry.text);
const failed = events.filter(e => e.method === 'Network.responseReceived' && e.params.response.status >= 400)
  .map(e => ({ status: e.params.response.status, url: e.params.response.url }));
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({ setup, f1, f2, f3, f4, f5, after, fly, errors, failed }, null, 2));
console.log('CONSOLE_ERRORS ' + JSON.stringify(errors));
console.log('FAILED_REQUESTS ' + JSON.stringify(failed));
ws.close(); chrome.kill();
