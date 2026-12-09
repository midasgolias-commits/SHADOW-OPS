/**
 * Bateria visual de animações na Favela (3ª pessoa, câmera orbital lateral).
 * Congela o jogo em momentos-chave para conferir pose, pés e arma.
 *
 * Uso:
 *   $env:FAVELA_SKIN='soldier'; $env:FAVELA_TEAM='att'; node tools/cdp_anim.mjs
 * Saída: renders/favela/anim/<skin>/*.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9240);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const SKIN = process.env.FAVELA_SKIN || 'bot';
const TEAM = process.env.FAVELA_TEAM || 'def';
const OUT = path.resolve(process.env.ANIM_OUT || `renders/favela/anim/${SKIN}`);
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', `chrome-anim-${SKIN}-${PORT}`);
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
await sleep(2500);
await js(`(() => { const g = window.__game;
  // pedido do dono: todo teste roda em silêncio (o som é provado por evento)
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  g.pause = () => {}; g.paused = false;
  // headless: o pointer lock real é negado; finge que o canvas está travado
  try { Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => g.renderer.domElement }); } catch {}
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden'); return true; })()`);
await sleep(800);

// posição livre na rua, de lado para a câmera orbital
// (a revisão G rodou contra a parede: posição travada e três PNGs idênticos;
//  agora corre no eixo livre do beco, com yaw 0 = rua abaixo)
const setup = await js(`(() => { const g = window.__game, p = g.player;
  // praça a oeste do campinho, na faixa z=15: piso plano e ~48 m livres no
  // eixo +X até o carro estacionado em x=26,5. Em z=20 o corredor estava cheio
  // de bancas/carros e a corrida batia em 3 m, deixando a câmera na coluna.
  p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2);
  p.health = 100; p.dead = false;
  for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
  p.toggleOrbit(); p.orbitYaw = -Math.PI / 2; p.orbitPitch = .06; p.orbitDist = 4.4;
  return { skin: g.avatarSkin, team: g.playerTeam, orbit: p.orbit, weapon: g.weapons.cur,
    pos: [+p.pos.x.toFixed(2), +p.pos.y.toFixed(2), +p.pos.z.toFixed(2)] }; })()`);
console.log('SETUP ' + JSON.stringify(setup));
await waitFor(() => js(`window.__game.player.grounded`), 60000, 500);
await sleep(600);

const report = { setup, shots: {} };
async function freeze(name, extra = '') {
  await sleep(120);
  const info = await js(`(() => { const g = window.__game, p = g.player, w = g.weapons;
    g.paused = true;
    return { name: ${JSON.stringify(name)}, weapon: w.cur, state: w.state, aim: +p.aim.toFixed(2),
      crouch: p.crouch, grounded: p.grounded, speed: +p.speed.toFixed(2), dead: p.dead,
      anim: g.anim.overName || null, animCur: g.anim.curName || null, animT: g.anim.over ? +g.anim.over.time.toFixed(2) : null,
      health: p.health, pos: [+p.pos.x.toFixed(2), +p.pos.y.toFixed(2), +p.pos.z.toFixed(2)], ${extra} }; })()`);
  const f = await shot(name);
  report.shots[name] = { info, file: f };
  console.log(name.toUpperCase() + ' ' + JSON.stringify(info));
  await js(`window.__game.paused = false; true`);
  return info;
}
async function clearKeys() {
  await js(`(() => { const p = window.__game.player; for (const k in p.keys) p.keys[k] = false; return true; })()`);
}

// Volta ao ponto aberto da praça antes de CADA estado de arma. Na H o teste
// corria 10 s, parava em (-19,01, 20) e a câmera ficava atrás da coluna do
// bar: 5 dos 8 stills mostravam parede. A coluna agora colide, mas o teste
// também não deve depender disso.
async function stage(yaw = -Math.PI / 2, orbitYaw = 0, pitch = 0) {
  await js(`(() => { const g = window.__game, p = g.player;
    p.respawn({ x: -22, y: 0, z: 15 }, ${yaw});
    p.health = 100; p.dead = false; p.pitch = ${pitch};
    if (!p.orbit) p.toggleOrbit();
    p.orbitYaw = ${orbitYaw}; p.orbitPitch = .06; p.orbitDist = 4.4;
    for (const b of g.bots?.bots || []) { b.alive = false; b.body?.group && (b.body.group.visible = false); }
    // headless desenha 1 quadro a cada ~2 s: força câmera + avatar + quadro
    // agora, senão o still seguinte ainda mostra a posição anterior.
    p.applyLook();
    g._updateAvatar?.(0);
    g.renderer.render(g.scene, g.camera);
    return true; })()`);
  await waitFor(() => js(`window.__game.player.grounded`), 60000, 500);
  await sleep(400);
}

// 1) parado
await freeze('1_idle');

// 2) correndo (lado) — espera a aceleração e o crossfade assentarem
await js(`(() => { const p = window.__game.player; p.keys.KeyW = true; p.keys.ShiftLeft = true; return true; })()`);
await waitFor(() => js(`window.__game.player.speed > 6.5`), 180000, 2000);
await sleep(1200);
const runA = await freeze('2_run');
await sleep(3200);
const runB = await freeze('2_run_b');
await sleep(3200);
const runC = await freeze('2_run_c');
report.runProof = {
  travelled: +Math.hypot(runA.pos[0] - runC.pos[0], runA.pos[2] - runC.pos[2]).toFixed(2),
  positions: [runA.pos, runB.pos, runC.pos],
  speeds: [runA.speed, runB.speed, runC.speed],
  animatedClips: [runA.animCur, runB.animCur, runC.animCur]
};
console.log('RUN_PROOF ' + JSON.stringify(report.runProof));

// 2a) provas determinísticas de deslocamento: o loop headless às vezes não
// desenha nenhum quadro entre dois stills e o RUN_PROOF sai 0,00 m mesmo com
// speed 7,22. Aqui o MESMO PlayerController.update é chamado com passo fixo e
// as teclas reais pressionadas. O testador I apontou que o antigo WALK_PROOF
// deixava ShiftLeft ligado e media corrida (7,22 m/s); agora mede de verdade
// caminhada (sem Shift) e corrida (com Shift) e restaura a posição.
const moveProof = await js(`(() => { const g = window.__game, p = g.player;
  const s = { x: p.pos.x, y: p.pos.y, z: p.pos.z,
              vx: p.vel.x, vy: p.vel.y, vz: p.vel.z,
              fwd: p.localVel.fwd, side: p.localVel.side };
  const reset = () => { p.pos.set(s.x, s.y, s.z); p.vel.set(0, 0, 0);
    p.localVel.fwd = 0; p.localVel.side = 0; p.speed = 0; };
  const measure = (shift) => {
    reset(); p.keys.KeyW = true; p.keys.ShiftLeft = shift;
    const x0 = p.pos.x, z0 = p.pos.z;
    for (let i = 0; i < 60; i++) { p.update(1 / 60); g._updateAvatar(1 / 60); }
    return { shift, from: [+x0.toFixed(2), +z0.toFixed(2)],
      to: [+p.pos.x.toFixed(2), +p.pos.z.toFixed(2)],
      travelled: +Math.hypot(p.pos.x - x0, p.pos.z - z0).toFixed(2),
      speed: +p.speed.toFixed(2), clip: g.anim.curName, steps: 60 };
  };
  const walk = measure(false);
  const run = measure(true);
  p.keys.KeyW = false; p.keys.ShiftLeft = false;
  reset();
  g.renderer.render(g.scene, g.camera);
  return { walk, run }; })()`);
report.walkProof = moveProof.walk;
report.runProofDet = moveProof.run;
console.log('WALK_PROOF ' + JSON.stringify(moveProof.walk));
console.log('RUN_PROOF_DET ' + JSON.stringify(moveProof.run));

// 2b) fases do ciclo de corrida: o headless avança ~0,1 s por quadro e três
// stills reais caíam sempre na mesma fase. Aqui o mixer avança 0,16 s por foto
// (posição congelada), mostrando as três passadas do clipe run_f.
const phaseShots = [];
await js(`window.__game.paused = true; true`);
// perfil do ciclo: câmera ao sul do corredor (orbitYaw=0), corpo ainda olhando
// para +X; o corredor z=15 está livre nas três posições A/B/C.
await js(`(() => { const g = window.__game, p = g.player;
  if (!p.orbit) p.toggleOrbit();
  p.orbitYaw = 0; p.orbitPitch = .06; p.orbitDist = 4.4; p.applyLook();
  g.renderer.render(g.scene, g.camera); return true; })()`);
// Fases determinísticas: em vez de somar 0,16 s (o headless avançava o mixer
// por conta própria e A/C caíam na mesma pose), fixa a ação de corrida em
// 6% / 40% / 73% do clipe e redesenha. H-05.
for (const [i, frac] of [[0, .06], [1, .40], [2, .73]]) {
  const st = await js(`(() => { const g = window.__game;
    // a prova determinística deixa o animador em idle; garante a ação run_f
    // (senão A/B/C saem paradas e o still não mostra o ciclo de corrida)
    let a = g.anim.curName === 'run_f' && g.anim.cur ? g.anim.cur : null;
    if (!a) {
      a = g.anim._act('run_f');
      if (!a) return { erro: 'sem run_f' };
      g.anim.mixer.stopAllAction();
      a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play();
      g.anim.cur = a; g.anim.curName = 'run_f';
    }
    if (!a) return { erro: 'sem ação' };
    const d = a.getClip().duration;
    a.paused = true; a.enabled = true; a.setEffectiveWeight(1);
    a.time = d * ${frac};
    g.anim.mixer.update(0);
    // a prova determinística resetou p.pos sem passar pelo avatar; recoloca o
    // corpo/arma na posição do jogador e deixa o animador no clipe run_f
    g.player.speed = 7.22; g.player.localVel.fwd = 7.22; g.player.localVel.side = 0;
    g._updateAvatar(0);
    g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
    g.renderer.render(g.scene, g.camera);
    return { cur: g.anim.curName, dur: +d.toFixed(3), t: +a.time.toFixed(3), phase: ${frac},
      pos: [+g.player.pos.x.toFixed(2), +g.player.pos.z.toFixed(2)] }; })()`);
  const f = await shot('2_run_pose_' + 'abc'[i]);
  phaseShots.push({ info: st, file: f });
  console.log('RUN_PHASE_' + 'abc'[i].toUpperCase() + ' ' + JSON.stringify(st));
}
report.runPhases = phaseShots;
await js(`(() => { const g = window.__game; if (g.anim.cur) g.anim.cur.paused = false;
  g.player.speed = 0; g.player.localVel.fwd = 0; g.player.localVel.side = 0;
  g.paused = false; return true; })()`);
await clearKeys();
await sleep(500);

// 2c) pisada (foot plant): o clipe de caminhada é amostrado em 24 fases e a
// altura dos ossos de pé/dedo é medida contra o chão. Antes a J-06 só dizia
// "não medido"; aqui ficam os nomes dos ossos, o contato e um still de perto.
const footPlant = await js(`(() => { const g = window.__game, p = g.player, a = g.anim._act('walk_f');
  if (!a) return { erro: 'sem walk_f' };
  g.paused = true; g.anim.mixer.stopAllAction();
  a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play();
  const bones = []; g.avatar.traverse(n => { if (n.isBone && /(foot|toe)/i.test(n.name)) bones.push(n); });
  if (!bones.length) return { erro: 'sem ossos de pé' };
  const V = g.camera.position.constructor, dur = a.getClip().duration, samples = [];
  for (let i = 0; i < 24; i++) {
    a.time = dur * i / 24; g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
    const row = { phase: +(i / 24).toFixed(3) };
    for (const b of bones) row[b.name] = +(b.getWorldPosition(new V()).y - p.pos.y).toFixed(3);
    samples.push(row);
  }
  const stats = bones.map(b => {
    const ys = samples.map(s => s[b.name]);
    const min = Math.min(...ys), max = Math.max(...ys);
    const contact = samples.filter(s => s[b.name] <= min + .012).map(s => s.phase);
    return { bone: b.name, min: +min.toFixed(3), max: +max.toFixed(3), range: +(max - min).toFixed(3),
      contactFrames: contact.length, contactPhases: contact.slice(0, 6) };
  });
  // fase com o pé mais baixo no chão, para o still de contato
  const low = samples.reduce((best, s) => {
    const v = Math.min(...bones.map(b => s[b.name]));
    return v < best.v ? { v, phase: s.phase } : best;
  }, { v: 1e9, phase: 0 });
  a.time = dur * low.phase; g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
  window.__footAct = a;
  return { clip: 'walk_f', dur: +dur.toFixed(2), bones: bones.map(b => b.name), samples: samples.length,
    stats, lowestPhase: low.phase, lowestY: +low.v.toFixed(3),
    grounded: p.grounded, footContact: stats.some(s => s.contactFrames >= 2) }; })()`);
console.log('FOOT_PLANT ' + JSON.stringify(footPlant));
report.footPlant = footPlant;
if (!footPlant.erro) {
  const fpShot = await js(`(() => { const g = window.__game, p = g.player, c = g.camera;
    window.__fpCam = { pos: c.position.clone(), quat: c.quaternion.clone(), fov: c.fov };
    c.position.set(p.pos.x + 1.7, p.pos.y + .55, p.pos.z);
    c.fov = 42; c.updateProjectionMatrix(); c.lookAt(p.pos.x, p.pos.y + .18, p.pos.z); c.updateMatrixWorld(true);
    g.held.update(true, null, 0); g.renderer.render(g.scene, g.camera);
    return { cam: c.position.toArray().map(v => +v.toFixed(2)), lowestPhase: ${footPlant.lowestPhase || 0},
      lowestY: ${footPlant.lowestY || 0}, footContact: ${!!footPlant.footContact} }; })()`);
  const f = await shot('6b_foot_plant');
  report.shots['6b_foot_plant'] = { info: fpShot, file: f };
  console.log('FOOT_SHOT ' + JSON.stringify(fpShot));
  await js(`(() => { const g = window.__game, c = window.__fpCam;
    if (c) { g.camera.position.copy(c.pos); g.camera.quaternion.copy(c.quat); g.camera.fov = c.fov; g.camera.updateProjectionMatrix(); }
    if (window.__footAct) window.__footAct.paused = false;
    g.paused = false; return true; })()`);
}
await sleep(400);

// 3) tiro de fuzil (sem luneta: a pose do personagem precisa aparecer)
await stage();
await js(`(() => { const g = window.__game, p = g.player;
  p.yaw = -Math.PI / 2; p.pitch = 0; p.orbitYaw = 0;
  g.weapons.scoped = false; g.weapons.fireDown = true; return true; })()`);
await waitFor(() => js(`window.__game.weapons.lastShot > 0.4`), 30000, 1000);
await freeze('3_fire', `lastShot: +g.weapons.lastShot.toFixed(2), flash: !!g.held?.flash?.group?.visible`);
await js(`window.__game.weapons.fireDown = false; true`);
await sleep(250);

// 3b) clarão forçado: dura 0,045–0,07 s e o headless desenha ~1 quadro a cada 2 s,
// então nenhum still de tiro real pegava o flash. Aqui ele é aceso e o quadro é
// desenhado na hora (mesma malha/material do tiro, só congelada para a foto).
await js(`(() => { const g = window.__game;
  g.paused = true; g.held.muzzleFlash(false, false);
  g.renderer.render(g.scene, g.camera);
  return { visible: !!g.held.flash.group.visible, t: +g.held.flash.t.toFixed(3) }; })()`);
const mz = await js(`(() => { const g = window.__game, f = g.held.flash, e = f.group.matrixWorld.elements;
  return { visible: !!f.group.visible, t: +f.t.toFixed(3), max: f.max,
    barrels: f.group.children.length, world: [+e[12].toFixed(2), +e[13].toFixed(2), +e[14].toFixed(2)] }; })()`);
report.muzzle = mz;
console.log('MUZZLE ' + JSON.stringify(mz));
console.log('SHOT ' + await shot('3b_muzzle'));
await js(`window.__game.paused = false; true`);
await sleep(250);

// 4) recarga: 3 fases do clipe (a J-06 só tinha um still ambíguo)
await stage();
await js(`(() => { const g = window.__game; g.weapons.scoped = false; g.weapons.reload(); return true; })()`);
await waitFor(() => js(`window.__game.weapons.state === 'reload'`), 15000, 500);
await js(`window.__game.paused = true; true`);
const reloadPhases = await js(`(() => { const g = window.__game;
  const a = g.anim?.over;
  if (!a) return { erro: 'sem ação de recarga' };
  a.paused = true; window.__reloadAct = a;
  return { dur: +a.getClip().duration.toFixed(2), name: g.anim.overName }; })()`);
console.log('RELOAD_PHASES ' + JSON.stringify(reloadPhases));
for (const [i, frac] of [[0, .12], [1, .5], [2, .88]]) {
  const info = await js(`(() => { const g = window.__game, a = window.__reloadAct;
    a.time = ${frac} * a.getClip().duration;
    g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
    g.held.update(true, null, 0);
    g.renderer.render(g.scene, g.camera);
    return { name: '4_reload_${'abc'[i]}', phase: ${frac}, t: +a.time.toFixed(2),
      dur: +a.getClip().duration.toFixed(2), weapon: g.weapons.cur }; })()`);
  const f = await shot('4_reload_' + 'abc'[i]);
  report.shots['4_reload_' + 'abc'[i]] = { info, file: f };
  console.log('RELOAD_' + 'ABC'[i] + ' ' + JSON.stringify(info));
}
copyFileSync(path.join(OUT, '4_reload_b.png'), path.join(OUT, '4_reload.png'));
await js(`(() => { const g = window.__game; if (window.__reloadAct) window.__reloadAct.paused = false; g.paused = false; return true; })()`);
await waitFor(() => js(`window.__game.weapons.state !== 'reload'`), 180000, 2000);

// 5) agachado
await stage();
await js(`(() => { const p = window.__game.player; p.keys.ControlLeft = true; p.pitch = .05; return true; })()`);
await waitFor(() => js(`window.__game.player.crouch`), 120000, 2000);
await sleep(300);
await freeze('5_crouch');
await clearKeys();
await sleep(400);

// 6) pulo: 3 fases do clipe em vez de um quadro aleatório (J-06).
// O mixer é congelado e a ação é posicionada à mão: antecipação (12%),
// ar (50%) e aterrissagem (88%), com o corpo subindo no quadro do ar.
await stage();
const jumpPhases = await js(`(() => { const g = window.__game, p = g.player;
  g.paused = true;
  const a = g.anim._act('jump');
  if (!a) return { erro: 'sem clipe jump' };
  g.anim.mixer.stopAllAction();
  a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); window.__jumpAct = a;
  return { dur: +a.getClip().duration.toFixed(2), baseY: +p.pos.y.toFixed(2), name: 'jump' }; })()`);
console.log('JUMP_PHASES ' + JSON.stringify(jumpPhases));
for (const [i, frac] of [[0, .12], [1, .5], [2, .88]]) {
  const info = await js(`(() => { const g = window.__game, p = g.player, a = window.__jumpAct;
    a.time = ${frac} * a.getClip().duration; p.pos.y = ${jumpPhases.baseY || 0} + ${frac === .5 ? .55 : 0};
    p.aim = 0; p.applyLook();
    g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
    g.held.update(true, null, 0);
    g.renderer.render(g.scene, g.camera);
    return { name: '6_jump_${'abc'[i]}', phase: ${frac}, t: +a.time.toFixed(2),
      dur: +a.getClip().duration.toFixed(2), posY: +p.pos.y.toFixed(2),
      anim: g.anim.curName }; })()`);
  const f = await shot('6_jump_' + 'abc'[i]);
  report.shots['6_jump_' + 'abc'[i]] = { info, file: f };
  console.log('JUMP_' + 'ABC'[i] + ' ' + JSON.stringify(info));
}
copyFileSync(path.join(OUT, '6_jump_b.png'), path.join(OUT, '6_jump.png'));
await js(`(() => { const g = window.__game, p = g.player; p.respawn({ x: -22, y: 0, z: 15 }, -Math.PI / 2); g.paused = false; return true; })()`);
await waitFor(() => js(`window.__game.player.grounded`), 60000, 500);

// 7) faca (sem clipes de faca: locomoção normal + golpe procedural). A J-02
// pedia lâmina legível e prova de dano: o alvo fica a 2 m, o arco do golpe é
// rodado de forma determinística (dano real) e o still de contato é o 7_knife.
await stage();
await js(`(() => { const g = window.__game; g.weapons.switchTo('knife'); return true; })()`);
await waitFor(() => js(`window.__game.weapons.cur === 'knife' && window.__game.weapons.state === 'ready'`), 60000, 1000);
const knife = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
  g.paused = true;
  const V = p.pos.constructor;
  const b = (g.bots?.bots || []).find(x => g.bots.isEnemy(g.bots.me, x)) || g.bots?.bots?.[0];
  if (!b) return { erro: 'sem bot' };
  const fwd = new V(-Math.sin(p.yaw), 0, -Math.cos(p.yaw));
  b.alive = true; b.hp = 1000; b.deadT = 0; b.hitT = 9;
  b.pos.set(p.pos.x + fwd.x * 2.0, p.pos.y, p.pos.z + fwd.z * 2.0);
  b.yaw = p.yaw + Math.PI; b.vel.set(0, 0, 0);
  b.body?.group && (b.body.group.visible = true, b.body.group.position.copy(b.pos), b.body.group.rotation.set(0, b.yaw + Math.PI, 0));
  p.pitch = -.02; p.recoil.p = p.recoil.y = 0; p.applyLook();
  w.state = 'ready'; w.t = Math.max(w.t, w.nextFire + .02); w.fireDown = false; w.clicked = false;
  const hp0 = b.hp;
  w._melee(w.w);
  for (let i = 0; i < 34; i++) { w.t += 1 / 60; w._swingUpdate(); }
  return { bot: b.name, skin: b.skin, hp0, hp1: b.hp, damage: hp0 - b.hp,
    swingDone: !w.swing, hit: !!g.lastHitmark, posBot: [+b.pos.x.toFixed(2), +b.pos.z.toFixed(2)] }; })()`);
console.log('KNIFE_DAMAGE ' + JSON.stringify(knife));
report.knife = knife;
// três fases do MESMO golpe: 0 / 0,15 s (contato) / 0,35 s (saída)
for (const [i, t] of [[0, 0], [1, .15], [2, .35]]) {
  const info = await js(`(() => { const g = window.__game, w = g.weapons, p = g.player;
    p.orbitYaw = .35; p.applyLook();
    w.meleeT = ${t}; g._updateAvatar(0); g.anim.mixer.update(0); g.avatar.updateMatrixWorld(true);
    g.held.update(true, null, 0);
    g.renderer.render(g.scene, g.camera);
    return { name: '7_knife_${'abc'[i]}', meleeT: ${t}, weapon: w.cur, blade: !!g.held?.cur,
      hp: (g.bots?.bots || []).find(x => x.name === ${JSON.stringify(knife.bot)})?.hp ?? null,
      hit: g.lastHitmark?.zone || null }; })()`);
  const f = await shot('7_knife_' + 'abc'[i]);
  report.shots['7_knife_' + 'abc'[i]] = { info, file: f };
  console.log('KNIFE_' + 'ABC'[i] + ' ' + JSON.stringify(info));
}
copyFileSync(path.join(OUT, '7_knife_b.png'), path.join(OUT, '7_knife.png'));
await js(`(() => { const g = window.__game; g.weapons.fireDown = false; g.paused = false; return true; })()`);
await sleep(350);

// 8) pistola
await stage();
await js(`(() => { const g = window.__game; g.weapons.switchTo('pistol'); return true; })()`);
await waitFor(() => js(`window.__game.weapons.cur === 'pistol' && window.__game.weapons.state === 'ready'`), 60000, 1000);
await js(`(() => { const g = window.__game; g.weapons.fireDown = true; g.weapons.clicked = true; return true; })()`);
for (let i = 0; i < 10; i++) {
  await sleep(2000);
  const st = await js(`(() => { const g = window.__game, w = g.weapons;
    return { cur: w.cur, state: w.state, lastShot: +w.lastShot.toFixed(2), t: +w.t.toFixed(2),
      mag: w.ammo[w.cur].mag, clicked: w.clicked, fireDown: w.fireDown, paused: g.paused }; })()`);
  console.log('PISTOL_WAIT ' + i + ' ' + JSON.stringify(st));
  if (st.lastShot > 1) break;
  await js(`(() => { const w = window.__game.weapons; w.fireDown = true; w.clicked = true; return true; })()`);
}
await sleep(120);
await freeze('8_pistol');
await js(`window.__game.weapons.fireDown = false; true`);
await sleep(300);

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
