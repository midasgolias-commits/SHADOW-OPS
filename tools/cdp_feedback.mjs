/**
 * Prova de feedback de arma (H-24): tiro real, impacto/faísca/decal, clarão,
 * recuo em dois quadros, ADS e hitmarker em alvo real.
 *
 * Uso: node tools/cdp_feedback.mjs
 * Saída: renders/favela/feedback/*.png + report.json
 *
 * O tiro usa a MESMA função do gatilho (WeaponSystem._shoot → _fireRay), com
 * o jogo pausado para o still sair no instante certo. O flash/hitmarker são
 * mantidos acesos só durante a foto (__holdHitmark / pausa), como já era
 * feito no 3b_muzzle do cdp_anim.
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9260);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const OUT = path.resolve(process.env.FEEDBACK_OUT || 'renders/favela/feedback_I');
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', `chrome-feedback-${PORT}`);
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
  source: `try{const L=JSON.parse(localStorage.getItem('shadowops.loadout')||'{}');L.skin='soldier';localStorage.setItem('shadowops.loadout',JSON.stringify(L))}catch{};try{const S=JSON.parse(localStorage.getItem('shadowops.settings')||'{}');S.volume=0;S.volMusica=0;S.volArmas=0;S.volAmbiente=0;localStorage.setItem('shadowops.settings',JSON.stringify(S))}catch{}`,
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
await sleep(2000);

await js(`(() => { const g = window.__game;
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  g.pause = () => {}; g.paused = false;
  try { Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => g.renderer.domElement }); } catch {}
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden');
  g.__holdHitmark = true;
  return true; })()`);
await sleep(800);

const report = { setup: {}, shots: {} };
async function freeze(name, extra = '') {
  const info = await js(`(() => { const g = window.__game, p = g.player, w = g.weapons;
    const pos = [+p.pos.x.toFixed(2), +p.pos.y.toFixed(2), +p.pos.z.toFixed(2)];
    g.renderer.render(g.scene, g.camera);
    return { name: ${JSON.stringify(name)}, weapon: w.cur, state: w.state, pos, pitch: +p.pitch.toFixed(3),
      aim: +p.aim.toFixed(2), scoped: !!w.scoped, fov: +g.camera.fov.toFixed(2), ${extra} }; })()`);
  const f = await shot(name);
  report.shots[name] = { info, file: f };
  console.log(name.toUpperCase() + ' ' + JSON.stringify(info));
  return info;
}

// Faixa livre z=15 da praça, olhando para o pilar de tijolo do canteiro em
// z=21,9 (7 m): impacto, faísca e marca ficam no centro do quadro. Em z=20 a
// mira caía na banca de madeira a 5 m.
const setup = await js(`(() => { const g = window.__game, p = g.player, w = g.weapons;
  p.respawn({ x: -22, y: 0, z: 15 }, Math.PI);
  p.health = 100; p.dead = false; p.pitch = -.04;
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  g.paused = true; p.applyLook();
  // pose de tiro (fire), sem ADS: o avatar continua visível, mas o fuzil sobe
  // ao ombro. Sem isto o teste atirava da pose idle e o clarão saía no quadril.
  w.scoped = true; p.aim = 0;
  for (let i = 0; i < 12; i++) g._updateAvatar?.(.05);
  g.renderer.render(g.scene, g.camera);
  const fwd = g.camera.getWorldDirection(new (g.camera.position.constructor)());
  const hit = g.world.raycast(g.camera.position, { x: fwd.x, y: fwd.y, z: fwd.z }, 80);
  return { skin: g.avatarSkin, team: g.playerTeam, weapon: g.weapons.cur, weaponName: g.weapons.w?.name,
    pos: [+p.pos.x.toFixed(2), +p.pos.y.toFixed(2), +p.pos.z.toFixed(2)],
    aimHit: hit ? { dist: +hit.dist.toFixed(2), tag: hit.tag, at: [+hit.point.x.toFixed(2), +hit.point.y.toFixed(2), +hit.point.z.toFixed(2)] } : null,
    decalsBefore: g.weapons.fx.decals.filter(d => d.visible).length }; })()`);
report.setup = setup;
console.log('SETUP ' + JSON.stringify(setup));

if (!setup.aimHit) {
  console.log('SEM PAREDE: o tiro não teria impacto; abortando.');
  writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
  ws.close(); chrome.kill(); process.exit(2);
}

// 1) tiro real: clarão + faísca + marca, no mesmo instante
const shotInfo = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
  w.state = 'ready'; w.t = Math.max(w.t, w.nextFire + .02); w.fireDown = false; w.clicked = false;
  const a = w.ammo[w.cur]; a.mag = Math.max(1, a.mag);
  p.applyLook(); w._shoot(w.w, a);
  const f = g.held?.flash;
  g.renderer.render(g.scene, g.camera);
  return { lastShot: +w.lastShot.toFixed(2), mag: a.mag, flash: !!f?.group?.visible,
    flashT: f ? +f.t.toFixed(3) : null, star: !!f?.star?.visible,
    decals: w.fx.decals.filter(d => d.visible).length, rc: { p: +w.rc.p.toFixed(4), y: +w.rc.y.toFixed(4) } }; })()`);
report.shots.fb_1_shot = { info: shotInfo, file: await shot('fb_1_shot') };
console.log('SHOT ' + JSON.stringify(shotInfo));

// 2) recuo: rajada real de 3 tiros (o mesmo _shoot do jogo), um still por
// tiro e o delta de pitch medido. O scoped=true acima é só a pose (fuzil no
// ombro); para medir o recuo de jogo sem ADS, desliga o scoped antes da rajada.
// Com recoil.p .026 e o fator .5, cada tiro sobe .013 rad; a rampa .1 dá
// .0143/.0156 no 2º/3º. Três tiros somam .0429 rad (~41 px em 900p).
const recSteps = [];
let recFile = '';
for (let i = 1; i <= 3; i++) {
  const info = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
    if (${i} === 1) { w.scoped = false;
      for (const d of w.fx.decals) d.visible = false;
      w.rc.p = w.rc.y = 0; w.burst = 0; p.recoil.p = p.recoil.y = 0; }
    w.t += .06;
    w._shoot(w.w, w.ammo[w.cur]);
    p.recoil.p = w.rc.p; p.recoil.y = w.rc.y; p.applyLook();
    g.renderer.render(g.scene, g.camera);
    const fov = g.camera.fov;
    const px = Math.round(Math.tan(w.rc.p) * (900 / 2) / Math.tan(fov * Math.PI / 360));
    return { n: ${i}, rc: { p: +w.rc.p.toFixed(4), y: +w.rc.y.toFixed(4) },
      p: +w.rc.p.toFixed(4), y: +w.rc.y.toFixed(4), px, fov: +fov.toFixed(2) }; })()`);
  recSteps.push(info);
  recFile = await shot('fb_2_recoil_' + i);
  report.shots['fb_2_recoil_' + i] = { info, file: recFile };
  console.log('RECOIL_' + i + ' ' + JSON.stringify(info));
}
const recoilInfo = { shots: 3, perShot: recSteps, total: recSteps[2].p, px: recSteps[2].px,
  rc: { p: recSteps[2].p, y: recSteps[2].y }, fov: recSteps[2].fov };
report.shots.fb_2_recoil = { info: recoilInfo, file: recFile };
console.log('RECOIL ' + JSON.stringify(recoilInfo));

// 2b) cap de rajada: dois tiros a mais (5 no total) e a recuperação com o
// gatilho solto. O cap .06 entra no 5º tiro (soma teórica .078). Depois esconde
// as marcas para a prova do decal começar limpa.
const burstInfo = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
  const perShot = [], fov = g.camera.fov;
  for (let i = 0; i < 2; i++) {
    w.t += .06; w._shoot(w.w, w.ammo[w.cur]);
    p.recoil.p = w.rc.p; p.recoil.y = w.rc.y; p.applyLook();
    perShot.push({ p: +w.rc.p.toFixed(4), y: +w.rc.y.toFixed(4) });
  }
  const capP = +w.rc.p.toFixed(4);
  w.fireDown = false; w.clicked = false;
  for (let i = 0; i < 10; i++) w.update(.05);
  const recoverP = +w.rc.p.toFixed(4);
  const px = Math.round(Math.tan(capP) * (900 / 2) / Math.tan(fov * Math.PI / 360));
  for (const d of w.fx.decals) d.visible = false;
  w.rc.p = w.rc.y = 0; w.burst = 0; p.recoil.p = p.recoil.y = 0; p.applyLook();
  g.renderer.render(g.scene, g.camera);
  return { shots: 5, added: perShot, capP, recoverP, px, fov: +fov.toFixed(2) }; })()`);
report.shots.fb_2b_burst = { info: burstInfo };
console.log('BURST5 ' + JSON.stringify(burstInfo));

// 3) ADS: mesmo caminho do botão direito (scoped + fov/pose), com o update real.
// O update do WeaponSystem só define aimTarget; quem leva p.aim até 1 é o
// PlayerController.update. Como o teste roda com passo fixo, seta o p.aim na
// mão e atualiza o avatar: a arma com a mira holográfica vai para a frente da
// câmera e o corpo some (é a leitura de "mira pela arma").
const adsInfo = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
  p.recoil.p = p.recoil.y = 0; w.scoped = true; p.aimTarget = 1; p.aim = 1;
  for (let i = 0; i < 50; i++) { w.update(.04); g._updateAvatar?.(.04); }
  p.aim = 1; p.applyLook(); g._updateAvatar?.(0); g.renderer.render(g.scene, g.camera);
  return { scoped: !!w.scoped, aimTarget: +p.aimTarget.toFixed(2), aim: +p.aim.toFixed(2),
    fov: +g.camera.fov.toFixed(2), zoomed: !!w._zoomed, scopeOn: !!w.scopeOn,
    avatar: g.avatar.visible, hud: w.hud() }; })()`);
report.shots.fb_3_ads = { info: adsInfo, file: await shot('fb_3_ads') };
console.log('ADS ' + JSON.stringify(adsInfo));

// 4) hitmarker num bot real, na frente do jogador (6 m)
const hmInfo = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
  w.scoped = false; w.update(.2); p.recoil.p = p.recoil.y = 0;
  const b = (g.bots?.bots || []).find(x => g.bots.isEnemy(g.bots.me, x)) || g.bots?.bots?.[0];
  if (!b) return { erro: 'sem bot' };
  p.respawn({ x: -22, y: 0, z: 15 }, Math.PI);
  p.pitch = -.16; p.health = 100; p.dead = false;
  p.applyLook();
  w.scoped = true; p.aim = 0;
  for (let i = 0; i < 12; i++) g._updateAvatar?.(.05);
  // põe o bot EXATAMENTE no raio da câmera: com o ombro a 0,48 m e o bot
  // centrado no eixo do jogador, o raio passava 8 cm ao lado do braço e o
  // tiro ia na parede (hitmarker ficava vazio). O x do raio em z=18,5 resolve.
  const cam = g.camera, fwd = cam.getWorldDirection(new (cam.position.constructor)());
  const tt = (18.5 - cam.position.z) / fwd.z;
  const bx = cam.position.x + fwd.x * tt;
  b.alive = true; b.hp = 100; b.deadT = 0;
  b.pos.set(bx, 0, 18.5); b.yaw = 0; b.vel.set(0, 0, 0);
  b.body?.group && (b.body.group.visible = true, b.body.group.position.copy(b.pos), b.body.group.rotation.set(0, b.yaw + Math.PI, 0));
  w.state = 'ready'; w.t = Math.max(w.t, w.nextFire + .02); w.fireDown = false; w.clicked = false;
  const a = w.ammo[w.cur]; a.mag = Math.max(1, a.mag);
  w._shoot(w.w, a);
  g.renderer.render(g.scene, g.camera);
  const el = document.getElementById('hitmark');
  return { bot: b.name, botHp: b.hp, hit: g.lastHitmark || null, cls: el?.className || '',
    flash: !!g.held?.flash?.group?.visible, decals: w.fx.decals.filter(d => d.visible).length }; })()`);
if (hmInfo.erro) console.log('HITMARKER ' + JSON.stringify(hmInfo));
else {
  report.shots.fb_4_hitmarker = { info: hmInfo, file: await shot('fb_4_hitmarker') };
  console.log('HITMARKER ' + JSON.stringify(hmInfo));
}

// 4b) hitmarker de CABEÇA (laranja, 260 ms) e de ABATE (vermelho, 420 ms).
// O mesmo tiro real, mirando no osso da cabeça / no peito com 1 de vida: a J-12
// só tinha a variante corpo e o CSS já previa .head e .kill.
async function markShot(name, kind) {
  const info = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
    w.scoped = false; w.update(.2); p.recoil.p = p.recoil.y = 0;
    const b = (g.bots?.bots || []).find(x => g.bots.isEnemy(g.bots.me, x)) || g.bots?.bots?.[0];
    if (!b) return { erro: 'sem bot' };
    p.respawn({ x: -22, y: 0, z: 15 }, Math.PI);
    p.pitch = -.16; p.health = 100; p.dead = false; p.applyLook();
    const cam = g.camera, fwd = cam.getWorldDirection(new (cam.position.constructor)());
    const tt = (18.5 - cam.position.z) / fwd.z;
    const bx = cam.position.x + fwd.x * tt;
    b.alive = true; b.hp = ${kind === 'kill' ? 1 : 1000}; b.deadT = 0; b.hitT = 9;
    b.pos.set(bx, 0, 18.5); b.yaw = 0; b.vel.set(0, 0, 0);
    b.body?.group && (b.body.group.visible = true, b.body.group.position.copy(b.pos), b.body.group.rotation.set(0, b.yaw + Math.PI, 0));
    g._updateAvatar?.(.05);
    const target = b.pos.clone(); target.y += ${kind === 'head' ? 1.66 : 1.12};
    for (let i = 0; i < 4; i++) { const d = target.clone().sub(cam.position); p.yaw = Math.atan2(-d.x, -d.z); p.pitch = Math.asin(d.y / d.length()); p.applyLook(); g._updateAvatar?.(0); }
    w.state = 'ready'; w.t = Math.max(w.t, w.nextFire + .02); w.fireDown = false; w.clicked = false;
    const a = w.ammo[w.cur]; a.mag = Math.max(1, a.mag);
    w._shoot(w.w, a);
    g.renderer.render(g.scene, g.camera);
    const el = document.getElementById('hitmark');
    return { bot: b.name, botHp: b.hp, hit: g.lastHitmark || null, cls: el?.className || '',
      pitch: +p.pitch.toFixed(3), decals: w.fx.decals.filter(d => d.visible).length }; })()`);
  if (info.erro) { console.log(name.toUpperCase() + ' ' + JSON.stringify(info)); return; }
  report.shots[name] = { info, file: await shot(name) };
  console.log(name.toUpperCase() + ' ' + JSON.stringify(info));
}
await markShot('fb_4b_head', 'head');
await markShot('fb_4c_kill', 'kill');

// 5) três marcas distintas: limpa as marcas anteriores e dispara 3 tiros com
// yaw ±.045 (≈22 cm de separação na parede a 2,5 m); a mira e o hitmarker
// somem para as marcas lerem. O relatório conta 3 e guarda a posição de cada.
const decalInfo = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  for (const d of w.fx.decals) d.visible = false;
  // a mira branca cobria o centro do decal no still; some com ela para a marca ler
  // (o main.js re-mostra #cross por classe a cada quadro; visibility inline vence)
  const crossEl = document.getElementById('cross');
  if (crossEl) crossEl.style.visibility = 'hidden';
  // o __holdHitmark do still 4 deixava o X aceso no centro, em cima do decal
  const hmEl = document.getElementById('hitmark');
  if (hmEl) hmEl.className = '';
  p.pos.set(-22, 0, 19.4); p.pitch = -.10; p.recoil.p = p.recoil.y = 0;
  const baseYaw = p.yaw;
  for (const off of [-.045, 0, .045]) {
    p.yaw = baseYaw + off; p.applyLook();
    w.t += .12; w._shoot(w.w, w.ammo[w.cur]);
    if (g.held?.flash) g.held.flash.update(.5);
  }
  p.yaw = baseYaw; p.pitch = -.10; p.recoil.p = p.recoil.y = 0; p.applyLook();
  for (let i = 0; i < 30; i++) w.fx.update(.05);
  g.renderer.render(g.scene, g.camera);
  const vis = w.fx.decals.filter(d => d.visible);
  return { decals: vis.length, marks: vis.map(d => ({ pos: [+d.position.x.toFixed(2), +d.position.y.toFixed(2), +d.position.z.toFixed(2)] })) }; })()`);
report.shots.fb_5_decal = { info: decalInfo, file: await shot('fb_5_decal') };
console.log('DECAL ' + JSON.stringify(decalInfo));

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
