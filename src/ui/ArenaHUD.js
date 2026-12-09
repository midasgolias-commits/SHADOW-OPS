import { ANIMS } from '../core/AnimTable.js';

/** Ordem de apresentação dos 42 clipes do operador (locomoção primeiro, depois tiro/agachado/pulo/morte). */
const ORDER = [
  'idle', 'walk_f', 'walk_b', 'walk_l', 'walk_r', 'walk_fl', 'walk_fr', 'walk_bl', 'walk_br',
  'run_f', 'run_b', 'run_l', 'run_r', 'run_fl', 'run_fr', 'run_bl', 'run_br',
  'sprint_f', 'sprint_b', 'sprint_l', 'sprint_r', 'sprint_fl', 'sprint_fr', 'sprint_bl', 'sprint_br',
  'fire', 'crouch_idle', 'crouch_f', 'crouch_b', 'crouch_l', 'crouch_r', 'crouch_fl', 'crouch_fr', 'crouch_bl', 'crouch_br',
  'crouch_fire', 'jump', 'jump_run', 'turn_l', 'turn_r', 'death', 'crouch_death'
];
const SKIN_NAME = { zombie_grim: 'GRIM', zombie_hazmat: 'HAZMAT', zombie_pxltiger: 'PXLTIGER', zombie_scream: 'SCREAM' };
const WEAPONS = [['rifle', 'Fuzil'], ['m4a1s', 'M4A1-S'], ['ak', 'AK-74'], ['smg2', 'SMG'], ['sniper2', 'Sniper'], ['shotgun', 'Escopeta'], ['pistol', 'Pistola'], ['magnum', 'Magnum'], ['knife', 'Faca'], ['faca2', 'Baioneta'], ['none', 'Sem arma']];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/**
 * Painel do CAMPO DE TESTES: escolhe qualquer animação no manequim, troca a arma da mão,
 * solta zumbis dos 4 tipos, liga/desliga o ataque e mostra o dano/reações em tempo real.
 */
export class ArenaHUD {
  constructor(root, hooks = {}) {
    this.root = root; this.hooks = hooks; this.game = null; this.built = false;
    this.clip = 'idle'; this.weapon = 'rifle'; this.logs = []; this.last = {};
    root.addEventListener('click', e => this._click(e));
    root.addEventListener('change', e => this._change(e));
    root.addEventListener('input', e => { if (e.target.id === 'arSpeed' && this.game?.testDummy) { this.game.testDummy.speed = +e.target.value; this._tagSpeed(); } });
    addEventListener('keydown', e => {
      if (!this.game || e.repeat || /input|select|textarea/i.test(e.target?.tagName || '')) return;
      const k = e.code;
      if (k === 'BracketLeft') { e.preventDefault(); this._step(-1); }
      else if (k === 'BracketRight') { e.preventDefault(); this._step(1); }
      else if (k === 'Backslash') { e.preventDefault(); this._playPause(); }
      else if (k === 'KeyZ') { e.preventDefault(); this._spawn(); }
      else if (k === 'KeyK') { e.preventDefault(); this.game.bots?.killAllZombies(); }
      else if (k === 'KeyH') { e.preventDefault(); this._hurt(); }
    });
  }

  show(game) {
    this.game = game;
    if (!this.built) this._build();
    this.root.classList.remove('hidden');
    this.clip = 'idle'; this._selectClip('idle');
    this._syncWeapon(); this._syncToggles(); this._renderStatus();
    this._log('Campo de testes pronto. [ ] troca a animação, \\ pausa, Z solta zumbi, K mata todos, H toma 10 de dano.', 'sys');
  }
  hide() { this.root.classList.add('hidden'); this.game = null; }
  get visible() { return !this.root.classList.contains('hidden'); }

  _build() {
    const R = this.root;
    R.innerHTML = `
      <div class="ar-head"><b>CAMPO DE TESTES</b><span id="arFps">—</span><button type="button" class="ar-x" data-a="exit" title="Sair para o menu">✕</button></div>
      <div class="ar-sec">
        <h4>ANIMAÇÃO DO OPERADOR</h4>
        <div class="ar-row"><button type="button" data-a="prev">◀</button><select id="arClip"></select><button type="button" data-a="next">▶</button></div>
        <div class="ar-row"><button type="button" data-a="play">Pausar</button><button type="button" data-a="restart">Reiniciar</button><label class="ar-lab">Vel <input id="arSpeed" type="range" min=".1" max="2" step=".05" value="1"><i id="arSpeedTxt">1.0×</i></label></div>
        <div class="ar-row"><button type="button" data-a="front">Trazer boneco</button><button type="button" data-a="reset">Voltar ao palco</button></div>
        <div class="ar-row"><select id="arWeapon">${WEAPONS.map(([id, n]) => `<option value="${id}">${n}</option>`).join('')}</select><button type="button" data-a="hidew">Esconder arma</button></div>
        <p class="ar-hint">O manequim toca o clipe inteiro; a arma fica presa na mão direita e a esquerda fecha no guarda-mão (igual ao jogo).</p>
      </div>
      <div class="ar-sec">
        <h4>ZUMBIS <small id="arAlive">0 vivos</small></h4>
        <div class="ar-row ar-wrap" id="arSpawn">
          ${Object.entries(SKIN_NAME).map(([k, n]) => `<button type="button" class="ar-z" data-z="${k}">+ ${n}</button>`).join('')}
          <button type="button" class="ar-z" data-z="+5">+ 5</button>
        </div>
        <div class="ar-row"><button type="button" data-a="passive">Passivos: desligado</button><button type="button" data-a="dmg">Dano: 1×</button></div>
        <div class="ar-row"><button type="button" data-a="kill">Matar todos</button><button type="button" data-a="hurt">Tomar 10 de dano</button></div>
        <div class="ar-log" id="arLog"></div>
      </div>
      <div class="ar-sec">
        <h4>STATUS</h4>
        <div id="arStatus" class="ar-status"></div>
        <p class="ar-hint">No mapa: palco (A), pátio dos zumbis (B), percurso de vault/escada/agachar (C) e faixa de 10/20/30 m a oeste.</p>
      </div>`;

    const sel = R.querySelector('#arClip');
    const clips = this.game?.assets?.clips || {};
    const names = [...ORDER.filter(n => clips[n]), ...Object.keys(clips).filter(n => !ORDER.includes(n)).sort()];
    sel.innerHTML = names.map(n => `<option value="${n}">${esc(ANIMS[n] || n)}</option>`).join('');
    this.clips = names; this.built = true;
  }

  _click(e) {
    const z = e.target.closest('[data-z]');
    if (z) { this._spawn(z.dataset.z === '+5' ? null : z.dataset.z, z.dataset.z === '+5' ? 5 : 1); return; }
    const b = e.target.closest('[data-a]'); if (!b) return;
    const a = b.dataset.a, g = this.game;
    if (a === 'exit') { this.hide(); this.hooks.onExit?.(); return; }
    if (!g) return;
    if (a === 'prev') this._step(-1);
    else if (a === 'next') this._step(1);
    else if (a === 'play') this._playPause();
    else if (a === 'restart') { this._selectClip(this.clip); }
    else if (a === 'front') { if (!g.testDummy) return; g.testDummyFront(); this._log('Manequim trazido para a frente do jogador.'); }
    else if (a === 'reset') { const d = g.testDummy; if (!d) return; d.obj.position.set(0, .3, 5); d.obj.rotation.y = 0; d.blob.position.set(0, .315, 5); this._log('Manequim de volta ao palco.'); }
    else if (a === 'hidew') { const d = g.testDummy; if (!d) return; d.showWeapon = !d.showWeapon; b.textContent = d.showWeapon ? 'Esconder arma' : 'Mostrar arma'; }
    else if (a === 'passive') { if (g.bots) { g.bots.passive = !g.bots.passive; this._syncToggles(); this._log(g.bots.passive ? 'Zumbis passivos: eles não atacam.' : 'Zumbis agressivos: vão perseguir e atacar.'); } }
    else if (a === 'dmg') { if (g.bots) { g.bots.zombieDamage = g.bots.zombieDamage >= 2 ? 0 : g.bots.zombieDamage + 1; if (g.bots.zombieDamage === 0) g.bots.zombieDamage = 0; this._syncToggles(); this._log('Dano dos zumbis: ' + (g.bots.zombieDamage === 0 ? 'desligado' : g.bots.zombieDamage + '×') + '.'); } }
    else if (a === 'kill') { g.bots?.killAllZombies(); }
    else if (a === 'hurt') this._hurt();
  }
  _change(e) {
    if (e.target.id === 'arClip') this._selectClip(e.target.value);
    else if (e.target.id === 'arWeapon') { this.weapon = e.target.value; this.game?.testDummyWeapon(this.weapon === 'none' ? null : this.weapon); this._log('Arma do manequim: ' + (WEAPONS.find(w => w[0] === this.weapon)?.[1] || 'nenhuma') + '.'); }
  }
  _step(d) {
    const list = this.clips || []; if (!list.length) return;
    const i = Math.max(0, list.indexOf(this.clip));
    this._selectClip(list[(i + d + list.length) % list.length]);
  }
  _selectClip(name) {
    this.clip = name;
    const sel = this.root.querySelector('#arClip'); if (sel) sel.value = name;
    this.game?.testDummyPlay(name);
    const btn = this.root.querySelector('[data-a="play"]'); if (btn) btn.textContent = 'Pausar';
    this._log('Animação: ' + (ANIMS[name] || name) + '.');
  }
  _playPause() {
    const d = this.game?.testDummy; if (!d?.action) return;
    d.action.paused = !d.action.paused;
    const btn = this.root.querySelector('[data-a="play"]'); if (btn) btn.textContent = d.action.paused ? 'Continuar' : 'Pausar';
  }
  _syncWeapon() {
    const d = this.game?.testDummy; if (!d) return;
    this.weapon = d.weapon || 'rifle';
    const sel = this.root.querySelector('#arWeapon'); if (sel) sel.value = d.showWeapon ? this.weapon : 'none';
  }
  _syncToggles() {
    const g = this.game; if (!g?.bots) return;
    const p = this.root.querySelector('[data-a="passive"]'), d = this.root.querySelector('[data-a="dmg"]');
    if (p) p.textContent = 'Passivos: ' + (g.bots.passive ? 'ligado' : 'desligado');
    if (d) d.textContent = 'Dano: ' + (g.bots.zombieDamage === 0 ? 'desligado' : g.bots.zombieDamage + '×');
  }
  _spawn(kind = null, n = 1) {
    const g = this.game; if (!g?.bots) { this._log('Sem zumbis nesta partida.', 'warn'); return; }
    for (let i = 0; i < n; i++) g.bots.addZombie(kind);
    this._log(`${n > 1 ? n + ' zumbis soltos' : 'Zumbi solto'}: ${kind ? SKIN_NAME[kind] || kind : 'tipo aleatório'}.`);
  }
  _hurt() {
    const g = this.game; if (!g?.player) return;
    const p = g.player; p.health = Math.max(0, p.health - 10);
    g.hooks.onDamage?.({ damage: 10, angle: 0, from: 'teste', health: p.health });
    this._log('Dano de teste: -10 (vida ' + Math.round(p.health) + ').', 'warn');
  }
  _tagSpeed() { const t = this.root.querySelector('#arSpeedTxt'); if (t) t.textContent = (+this.root.querySelector('#arSpeed').value).toFixed(1) + '×'; }

  zombieEvent(e) {
    const name = e.name || 'ZUMBI';
    if (e.type === 'saw') this._log(`${name} viu você e começou a perseguir.`);
    else if (e.type === 'swing') this._log(`${name} atacou!`);
    else if (e.type === 'attack') this._log(`${name} acertou: -${e.damage}.`, 'bad');
    else if (e.type === 'hit') this._log(`${name} levou ${e.damage} de dano (vida ${e.hp}).`);
    else if (e.type === 'death') this._log(`${name} morreu${e.head ? ' (cabeça)' : ''}.`, 'ok');
    else if (e.type === 'playerHit') this._log(`Você levou -${e.damage} de ${name} (vida ${e.hp}).`, 'bad');
    else if (e.type === 'spawn') this._log(`${name} entrou no mapa.`, 'sys');
  }
  _log(t, cls = '') {
    this.logs.unshift({ t: new Date().toLocaleTimeString('pt-BR', { hour12: false }), m: t, cls });
    if (this.logs.length > 14) this.logs.pop();
    const el = this.root.querySelector('#arLog'); if (!el) return;
    el.innerHTML = this.logs.map(l => `<div class="${l.cls}"><time>${l.t}</time>${esc(l.m)}</div>`).join('');
  }
  _renderStatus() {
    const g = this.game; if (!g) return;
    const alive = g.bots?.bots?.filter(b => b.alive).length || 0;
    const a = this.root.querySelector('#arAlive'); if (a) a.textContent = alive + ' vivos';
    const st = this.root.querySelector('#arStatus'); if (st) {
      const p = g.player;
      st.innerHTML = `<div><span>Vida</span><b>${Math.round(p?.health ?? 0)}</b></div><div><span>Velocidade</span><b>${(p?.speed || 0).toFixed(1)} m/s</b></div><div><span>Zumbis vivos</span><b>${alive}</b></div><div><span>Clipes</span><b>${Object.keys(g.assets?.clips || {}).length}</b></div>`;
    }
  }
  update(fps) {
    if (!this.visible) return;
    const f = this.root.querySelector('#arFps'); if (f) f.textContent = (fps || 0) + ' FPS';
    const g = this.game; if (!g) return;
    if (g.bots) {
      const alive = g.bots.bots.filter(b => b.alive).length;
      const a = this.root.querySelector('#arAlive'); if (a) a.textContent = alive + ' vivos';
      const st = this.root.querySelector('#arStatus');
      if (st) st.innerHTML = `<div><span>Vida</span><b>${Math.round(g.player?.health ?? 0)}</b></div><div><span>Velocidade</span><b>${(g.player?.speed || 0).toFixed(1)} m/s</b></div><div><span>Zumbis vivos</span><b>${alive}</b></div><div><span>Clipes</span><b>${Object.keys(g.assets?.clips || {}).length}</b></div>`;
    }
  }
}
