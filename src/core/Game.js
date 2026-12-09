import * as THREE from 'three';
import { FirstPersonView } from '../player/FirstPersonView.js';
import { ProceduralAudio } from '../audio/ProceduralAudio.js';
import { Announcer } from '../audio/Announcer.js';
import { CollisionWorld } from '../world/CollisionWorld.js';
import { PlayerController } from '../player/PlayerController.js';
import { PM } from '../utils/ProceduralMaterials.js';
import { buildMapData, buildRangeData } from '../world/MapData.js';
import { buildCeleiro } from '../world/CeleiroMap.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RangeTraining } from '../modes/RangeTraining.js';
import { OnlineMatch } from '../net/OnlineMatch.js';
import { MapBuilder } from '../world/MapBuilder.js';
import { Navigation } from '../world/Navigation.js';
import { WeaponSystem, AIM } from '../weapons/WeaponSystem.js';
import { WEAPONS } from '../weapons/Weapons.js';
import { BotManager } from '../bots/BotManager.js';
import { Assets } from './Assets.js';
import { CharacterAnimator } from '../player/CharacterAnimator.js';
import { applyKnifeSlash, KNIFE_SLASH } from '../player/KnifeSlash.js';
import { HeldWeapon, WEAPON_MODELS, setScopeCut, ensureWeaponEnv } from '../weapons/WeaponModels.js';
import { vfov } from './Fov.js';
import { loadGrips, vmFor, VM_KIT, sceneOf } from '../weapons/Grips.js';
import { poseOf, applyPose } from '../player/Poses.js';
import { SETTINGS_DEFAULTS } from '../ui/Settings.js';
import { getLoadout, loadoutWeapons } from '../ui/Loadout.js';
import { GrenadeSystem } from '../weapons/Grenades.js';
import { blobShadow } from '../world/BlobShadow.js';
import { recordMatch } from './Stats.js';

// mira de pistola: o cotovelo esquerdo cai (apoio embaixo da arma, como no Terminal War)
const AIM_POLE = new THREE.Vector3(0, -1, 0);
// cápsula ejetada (temporários por tiro, sem alocar)
const _ejP = new THREE.Vector3(), _ejQ = new THREE.Quaternion();

const DEATH_DELAY = 3.2; // segundos até o jogador reaparecer (o competitivo passa a usar rodadas na Parte 5)

const DEFAULTS = { sens: 1, fov: 80, volume: .6, quality: 'high', ...SETTINGS_DEFAULTS };
const STEP = 1 / 120; // passo fixo de física

/** CELEIRO: o visual é montado em tempo de execução (geometria própria + 6 GLBs + texturas).
 *  Monta uma vez e reaproveita entre partidas (o grupo é preservado no stop(), como os modelos de assets). */
let _celeiro = null;
function getCeleiro() {
  if (!_celeiro) _celeiro = buildCeleiro(THREE, { basePath: 'assets/maps/celeiro/', GLTFLoader });
  return _celeiro;
}

export class Game {
  constructor(host) {
    this.hooks = {}; this.mode = null; this.running = false; this.paused = false;
    this.settings = this._load();
    this.audio = new ProceduralAudio(); this.audio.setVolume(this.settings.volume);
    this.audio.setCategoria('armas', this.settings.volArmas ?? 1); this.audio.setCategoria('ambiente', this.settings.volAmbiente ?? 1);
    this.announcer = new Announcer(this.audio);   // locutor (sons escolhidos na ferramenta de Sons do Lab)
    this.renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    host.appendChild(this.renderer.domElement);
    this.camera = new THREE.PerspectiveCamera(this.settings.fov, 1, .05, 300);
    this.scene = new THREE.Scene(); this.world = new CollisionWorld(); this.player = null; this.weapons = null; this.bots = null; this.deadT = 0;
    this.assets = new Assets(); this.avatar = null; this.anim = null;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace; this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = 1.05;
    this.clock = new THREE.Clock(); this._fpsT = 0; this._fpsN = 0; this.fps = 0; this.time = 0;
    this._applyQuality();
    addEventListener('resize', () => this._resize()); this._resize();
    addEventListener('keydown', e => {   // Esc com o teclado preso (tela cheia): pausa do mesmo jeito
      if (e.code === 'Escape' && this.running && !this.paused && document.pointerLockElement && navigator.keyboard && document.fullscreenElement) document.exitPointerLock();
    });
    addEventListener('keydown', e => {   // F: inspecionar a arma (viewmodel novo da pistola, 1ª pessoa)
      if (e.code === 'KeyF' && !e.repeat && this.running && !this.paused && document.pointerLockElement && !this.nades?.equipped && this.weapons?.state === 'ready') this.fpv?.inspect();
    });
    addEventListener('keydown', e => {   // V: alterna 1ª / 3ª pessoa
      if (e.code === 'KeyV' && !e.repeat && this.running && !this.paused && document.pointerLockElement) { this.setSetting('firstPerson', !this.settings.firstPerson); this.hooks.onView?.(this.settings.firstPerson); }
    });
    document.addEventListener('pointerlockchange', () => {
      if (document.pointerLockElement) { this.paused = false; this.hooks.onResume?.(); }
      else if (this.running && !this.paused) this.pause();
    });
  }

  _load() {
    let s; try { s = { ...DEFAULTS, ...JSON.parse(localStorage.getItem('shadowops.settings') || '{}') }; } catch { s = { ...DEFAULTS }; }
    // câmera medida do Terminal War: quem tinha a câmera antiga salva recebe o enquadramento novo uma vez; depois pode ajustar à vontade
    if (s.camVer !== 6) { Object.assign(s, { camDist: DEFAULTS.camDist, camSide: DEFAULTS.camSide, camHeight: DEFAULTS.camHeight, fov: DEFAULTS.fov, camVer: 6 }); try { localStorage.setItem('shadowops.settings', JSON.stringify(s)); } catch {} }
    return s;
  }
  setSetting(k, v) {
    this.settings[k] = v;
    try { localStorage.setItem('shadowops.settings', JSON.stringify(this.settings)); } catch {}
    if (k === 'fov') { this.camera.fov = vfov(v, this.camera.aspect); this.camera.updateProjectionMatrix(); }
    if (k === 'volume') this.audio.setVolume(v);
    if (k === 'volArmas') this.audio.setCategoria('armas', v);
    if (k === 'volAmbiente') this.audio.setCategoria('ambiente', v);
    if (k === 'fullscreen' && !v) { navigator.keyboard?.unlock?.(); if (document.fullscreenElement) document.exitFullscreen?.().catch?.(() => {}); }
    if (k === 'quality') this._applyQuality();
    if (k === 'firstPerson' && this.player) { this.player.firstPerson = !!v && !this.player.dead; this.player.applyLook(); }
    if (k.startsWith('cam') && this.player) { if (k === 'camDist') this.player.camDist = v; this.player.applyLook(); }   // câmera da 3ª pessoa muda na hora (também com o jogo pausado)
  }
  _applyQuality() {
    const q = this.settings.quality;
    this.renderer.setPixelRatio(q === 'low' ? .75 : q === 'medium' ? 1 : Math.min(devicePixelRatio, 2));
    this.renderer.shadowMap.enabled = q !== 'low';
    if (this.sun) {
      const sz = q === 'high' ? 2048 : 1024;
      if (this.sun.shadow.mapSize.x !== sz) { this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; this.sun.shadow.mapSize.set(sz, sz); }
    }
  }
  _resize() {
    this.renderer.setSize(innerWidth, innerHeight);
    this.camera.aspect = innerWidth / innerHeight;
    if (!this.weapons?.scoped) this.camera.fov = vfov(this.settings.fov, this.camera.aspect);
    this.camera.updateProjectionMatrix();
  }

  start(mode, config = null) {
    this.stop(); this.mode = mode; this.config = config; this.audio.init(); this.audio.play('ui'); this._t0 = performance.now(); this.finished = false;
    this.matchWon = null; this._ms = { hs: 0, dmg: 0, assists: 0, hit: new Set() };   // carreira (Stats.js): o fim da partida põe finished/matchWon
    this.announcer.reset(); this.announcer.say('inicio', 250);
    this._refreshGrips();
    this._buildMap();
    this.player = new PlayerController(this.camera, this.world, this.settings, this.audio);
    this.player.onOrbit = on => this.hooks.onOrbit?.(on);
    this.player.onLeaveFirstPerson = () => { this.setSetting('firstPerson', false); this.hooks.onView?.(false); };
    const sp = this.mapData.spawns;
    const me = config?.me;
    const pt = mode === 'competitive'
      ? { ...(me?.team === 'def' ? sp.defenders : sp.attackers)[me?.slot ?? 2] }
      : mode === 'training' ? { ...sp.dm[0] }   // treino: dentro da baia, olhando para os alvos
      : (mode === 'dayz' || mode === 'test') ? { ...sp.dm[0], yaw: sp.dm[0].yaw ?? 0 }   // CAMPO DE TESTES: sempre no mesmo ponto, olhando o palco
      : config?.online ? { ...sp.dm[(config.online.slot ?? 0) * 3 % sp.dm.length], yaw: Math.random() * Math.PI * 2 }   // online: cada um num ponto diferente
      : { ...sp.dm[Math.floor(Math.random() * sp.dm.length)], yaw: Math.random() * Math.PI * 2 };
    this.player.respawn(new THREE.Vector3(pt.x, pt.y || 0, pt.z), pt.yaw);   // y: piso do ponto (mapas com altura)
    if (this.player.orbit) this.player.onOrbit?.(true);   // dica da câmera GTA no começo da partida
    this.player.vaultCurve = this.assets.clips.knife_vault?.userData?.root || null;   // caminho do Big Jump (salto por cima)
    this.camera.fov = vfov(this.settings.fov, this.camera.aspect); this.camera.updateProjectionMatrix();
    // Parte 3: todas as armas liberadas em todos os modos (a economia do competitivo restringe isso na Parte 5)
    this.weapons = new WeaponSystem({
      camera: this.camera, scene: this.scene, world: this.world, player: this.player, audio: this.audio,
      settings: this.settings, hooks: this.hooks, active: () => this.running && !this.paused && !this.player.dead && !!document.pointerLockElement && !this.nades?.equipped,   // granada na mão: a arma não atira
      loadout: loadoutWeapons(this.loadout = config?.loadout || getLoadout()),   // só as 3 armas da mochila (1 principal, 2 secundária, 3 faca)
      infiniteAmmo: mode === 'training'   // treino: munição infinita
    });
    // carreira: todo alvo (bots, amigos online) entra por addHitTester; o dano que EU causo passa por _dealt
    const addT = this.weapons.addHitTester.bind(this.weapons);
    this.weapons.addHitTester = fn => addT((o, d, max) => { const r = fn(o, d, max); if (r?.damage) { const dmg = r.damage; r.damage = (n, info) => this._dealt(r.who, n, info?.zone, () => dmg(n, info)); } return r; });
    this._makeAvatar();
    if (this.mode === 'test') this._makeTestDummy();
    // Parte 4: bots (só quando a sala tem bots; o treino ainda não tem)
    this.deadT = 0; this.bots = null;
    if (config?.bots?.length) {
      this.bots = new BotManager({ scene: this.scene, world: this.world, nav: this.nav, map: this.mapData, player: this.player,
        weapons: this.weapons, audio: this.audio, camera: this.camera, hooks: this.hooks, cfg: config, assets: this.assets,
        onPlayerDeath: src => this._playerDied(src) });
      this.weapons.onShot = w => this.bots.playerShot(w);
      this.bots.spawnAll();
      // assistência: bot que eu acertei e outro matou
      const bk = this.bots.botKilled.bind(this.bots), meA = this.bots.me;
      this.bots.botKilled = (b, src) => { const ms = this._ms; if (ms?.hit.delete(b) && src?.from !== meA) ms.assists++; return bk(b, src); };
    }
    this.range = mode === 'training' ? new RangeTraining(this) : null;   // treino: bots-alvo, botão do menu (E), todas as armas
    this.online = config?.online ? new OnlineMatch(this, config.online) : null;   // online: os amigos (Net.js / OnlineMatch.js)
    if (this.online) {   // online: quem morre avisa se foi na cabeça (meu tiro só manda o dano, não sabe se matou)
      const om = this.online, msg = om._msg.bind(om);
      om._msg = m => { if (m?.t === 'ev' && m.e === 'death' && m.killer === om.me && m.victim !== om.me && m.head && this._ms) this._ms.hs++; return msg(m); };
    }
    this._makeGrenades(mode);
    this.hooks.onStart?.(this.mapData);
    this.time = 0; this.running = true; this.paused = false; this.clock.getDelta();
    this._lock();
    this._raf = requestAnimationFrame(() => this._frame());
  }
  /** Granada (tecla 4 / G): física, prévia do arco e dano em área ligados aos alvos que existem nesta partida. */
  _makeGrenades(mode) {
    this.nades = null;
    if (!this.assets.grenade) { console.error('Granada indisponível: o modelo não carregou.'); return; }
    const N = this.nades = new GrenadeSystem(this, this.assets.grenade, { infinite: mode === 'training' });
    const me = this.player;
    if (mode !== 'training') N.addAreaTarget(() => [{ key: 'me', name: 'você', pos: me.pos, alive: !me.dead, hurt: n => this._selfBlast(n) }]);
    if (this.bots) N.addAreaTarget(() => this.bots.bots.filter(b => b.alive && this.bots.isEnemy(this.bots.me, b)).map(b => ({ key: b, name: b.name, pos: b.pos, alive: true,
      hurt: n => this._dealt(b, n, 'body', () => b.takeDamage(n, { from: this.bots.me, zone: 'body', weapon: 'grenade', dist: 0 })) })));
    if (this.range) N.addAreaTarget(() => this.range.dummies.filter(b => b.on).map(b => ({ key: b, name: b.name, pos: b.pos, alive: true,
      hurt: n => { b.hit(n, 'body'); this.hooks.onRangeHit?.({ bot: b.name, damage: n, zone: 'body', total: b.total, hits: b.hits }); } })));
    if (this.online) N.addAreaTarget(() => [...this.online.remotes.values()].filter(r => r.alive && r.seen).map(r => ({ key: r, name: r.name, pos: r.pos, alive: true,
      hurt: n => this._dealt(r, n, 'body', () => this.online.net.sendGame({ t: 'ev', e: 'hit', to: r.id, dmg: n, zone: 'body', w: 'grenade' })) })));
  }
  /** Dano da minha própria granada (sem ponto de abate para mim). */
  _selfBlast(n) {
    const p = this.player; if (p.dead || p.health <= 0) return;
    p.health = Math.max(0, p.health - n);
    this.hooks.onDamage?.({ damage: n, angle: 0, from: 'sua granada', health: p.health });
    if (p.health > 0) return;
    const name = this.config?.me?.name || 'Você';
    if (this.bots) this.bots.scores.player.deaths++;
    if (this.online) { const o = this.online, sc = o.scores[o.me]; if (sc) sc.deaths++; o.net.sendGame({ t: 'ev', e: 'death', victim: o.me, vName: o.net.name, killer: o.me, kName: o.net.name, w: 'grenade', head: false }); }
    this.hooks.onKill?.({ killer: name, victim: name, weapon: 'grenade', head: false, killerIsMe: false, victimIsMe: true });
    this._playerDied({ from: { name }, weapon: 'grenade', zone: 'body' });
  }
  _lock() {
    try { const r = this.renderer.domElement.requestPointerLock(); r?.catch?.(() => this.pause()); } catch { this.pause(); }
    // "Tela cheia ao jogar": em tela cheia o navegador deixa o jogo segurar o teclado (Ctrl+W não fecha a aba ao agachar andando)
    if (this.settings.fullscreen && !document.fullscreenElement) {
      document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).then(() => navigator.keyboard?.lock?.()).catch(() => {});
    } else if (this.settings.fullscreen) navigator.keyboard?.lock?.().catch?.(() => {});
  }
  pause() {
    if (!this.running || this.paused) return; this.paused = true; this.audio.stopLoops?.();
    if (this.range?.menuOpen) return;   // treino: o menu do E já está na tela (não mostra a pausa)
    this.hooks.onPause?.();
  }
  resume() { this.audio.init(); this._lock(); this._refreshGrips(); }
  /** Relê os ajustes salvos no Lab de Armas (assim o que você salvou no Lab vale na próxima partida / ao voltar da pausa, sem recarregar a página). */
  _refreshGrips() { loadGrips().then(() => { if (this.fpv) this.fpv.fs = null; if (this.held) this.held.snap = true; }).catch(() => {}); }

  /** XP da partida (patentes): +100 por abate, +30 por minuto jogado (até 20 min), +150 se terminou a partida. O treino não dá XP. */
  _matchXp() {
    if (!this.running || this.mode === 'training' || !this._t0) return null;
    const sc = this.bots?.scores.player || this.online?.myScore || { kills: 0, deaths: 0 };
    const min = Math.min(20, (performance.now() - this._t0) / 60000);
    if (min < .5 && !sc.kills) return null;   // entrou e saiu na hora: não conta
    const xp = sc.kills * 100 + Math.floor(min) * 30 + (this.finished ? 150 : 0);
    return { xp, kills: sc.kills, minutes: Math.floor(min), finished: !!this.finished };
  }
  /** Carreira: dano que eu causei (sem passar da vida que o alvo tinha), abate na cabeça e quem eu acertei (para assistência). */
  _dealt(who, n, zone, fn) {
    const hp = typeof who?.hp === 'number' ? Math.max(0, who.hp) : n, res = fn(), ms = this._ms;
    if (ms) { ms.dmg += Math.min(n, hp); if (who) ms.hit.add(who); if (res?.kill && zone === 'head') ms.hs++; }
    // hitmarker: dano confirmado no alvo (o CSS já tinha #hitmark; o JS nunca
    // acendia). Cabeça fica laranja, abate fica vermelho e dura mais.
    this._hitmark?.(zone === 'head', !!res?.kill);
    return res;
  }
  _hitmark(head, kill) {
    if (typeof document === 'undefined') return;
    const el = document.getElementById('hitmark'); if (!el) return;
    el.className = 'on' + (head ? ' head' : '') + (kill ? ' kill' : '');
    clearTimeout(this._hmT);
    // __holdHitmark: só as capturas usam (o flash também é encenado); mantém
    // o ícone aceso enquanto a foto é tirada, sem mudar o tempo de jogo.
    if (!this.__holdHitmark) this._hmT = setTimeout(() => { el.className = ''; }, kill ? 420 : 260);
    this.lastHitmark = { head, kill, zone: head ? 'head' : 'body', t: performance.now() };
  }
  /** Carreira (Stats.js): grava a partida uma vez, no stop() (fim ou saída no meio). O treino não conta (Stats.js também ignora). */
  _recordStats() {
    if (!this.running || !this._t0 || (this.mode !== 'competitive' && this.mode !== 'deathmatch')) return;
    const sc = this.bots?.scores.player || this.online?.myScore || { kills: 0, deaths: 0 }, ms = this._ms || {};
    try { recordMatch({ mode: this.mode, map: this.config?.mapId || 'warehouse', kills: sc.kills, deaths: sc.deaths, assists: ms.assists || 0,
      headshots: ms.hs || 0, damage: ms.dmg || 0, won: this._won(sc), minutes: (performance.now() - this._t0) / 60000, online: !!this.online }); } catch {}
    this._ms = null;
  }
  /** Venceu? Só com a partida terminada (this.finished). matchWon (o fim da partida põe) manda; sem ele, no mata-mata vale o maior placar. */
  _won(sc) {
    if (!this.finished) return null;   // saiu no meio: não sabe
    if (typeof this.matchWon === 'boolean') return this.matchWon;
    if (this.mode !== 'deathmatch') return null;   // competitivo: precisa do resultado das rodadas (Parte 5)
    const all = Object.values(this.bots?.scores || this.online?.scores || {}), top = Math.max(0, ...all.map(s => s.kills || 0));
    return sc.kills > 0 && sc.kills >= top;
  }
  stop() {
    this._recordStats();
    const xp = this._matchXp(); this._t0 = 0; if (xp && xp.xp > 0) try { this.onXp?.(xp); } catch {}
    this.running = false; cancelAnimationFrame(this._raf);
    if (document.pointerLockElement) document.exitPointerLock();
    this.range?.dispose(); this.range = null;
    this.nades?.dispose(); this.nades = null;
    this.online?.dispose(); this.online = null;
    this.bots?.dispose(); this.bots = null;
    this.weapons?.dispose(); this.weapons = null;
    this.player?.dispose(); this.player = null;
    this.anim?.dispose(); this.anim = null; this.testDummyDispose(); this.avatar = null; this.held?.dispose(); this.held = null; this.fpv?.dispose(); this.fpv = null;
    // modelos carregados de arquivo (mapa, personagens e suas cópias) ficam em memória para a próxima partida
    const keep = []; this.scene.traverse(o => { if (o.userData.asset || o.userData.instance) keep.push(o); });
    for (const o of keep) o.parent?.remove(o);
    this.scene.traverse(o => { o.geometry?.dispose(); o.dispose?.(); });
    this.sun?.shadow.map?.dispose(); this.mapBuilder?._headMat?.dispose(); this.mapBuilder = null; this.nav = null;
    this.scene.clear(); PM.disposeAll(); this.world.clear(); this.sun = null;
  }

  _playerDied(src) {
    this.nades?.reset();
    this.player.dead = true; this.deadT = DEATH_DELAY;
    this.hooks.onPlayerDeath?.({ by: src.from?.name, weapon: src.weapon, head: src.zone === 'head', delay: DEATH_DELAY });
  }
  _respawnPlayer() {
    const sp = this.bots ? this.bots.spawnPointFor(this.bots.me) : this.online ? this.online.spawnPoint() : this.mapData.spawns.dm[0];
    this.player.respawn(new THREE.Vector3(sp.x, sp.y || 0, sp.z), sp.yaw ?? 0);
    this.weapons.refill(); this.nades?.reset(); this.nades?.refill(); this.hooks.onRespawn?.();
  }

  _buildMap() {
    const s = this.scene;
    this.camera.near = .05; this.camera.far = 300;   // galpões e treino: perto e curto
    if (this.mode === 'training') return this._buildRange();
    const mapId = this.config?.mapId || 'warehouse';
    const celeiro = mapId === 'celeiro', favela = mapId === 'favela', test = mapId === 'teste';
    if (favela) this.camera.far = 520;   // serra e prédios de fundo
    if (test) this.camera.far = 260;
    this.renderer.toneMappingExposure = test ? 1.0 : favela ? 1.06 : 1.05;
    // CAMPO DE TESTES: dia claro e neutro (nada de esconder o personagem no escuro);
    // Favela: tarde carioca com céu azul-acinzentado, não salmão. O tom quente fica só no sol rasante.
    const sky = test ? 0x9fc9e8 : favela ? 0x9fb6c6 : celeiro ? 0x9fb8c9 : 0x8fa3b2;
    const skyTex = favela ? this.assets.maps.favela?.userData?.sky : null;
    if (skyTex) { s.background = skyTex; s.backgroundBlurriness = .015; }
    else s.background = new THREE.Color(sky);
    s.fog = new THREE.Fog(test ? 0xbcd8ea : favela ? 0xc2cdd5 : sky, test ? 150 : favela ? 95 : celeiro ? 70 : 60, test ? 300 : favela ? 470 : celeiro ? 190 : 160);
    s.add(new THREE.HemisphereLight(test ? 0xeaf4ff : favela ? 0xe8f2ff : 0xdfe8f0, test ? 0x7d8574 : favela ? 0x6a5a4a : 0x5a5248, test ? 1.35 : favela ? 1.0 : 1.5));
    s.add(new THREE.AmbientLight(0xffffff, test ? .30 : favela ? .15 : .35));
    const sun = this.sun = new THREE.DirectionalLight(test ? 0xfff4dc : favela ? 0xffd2a4 : 0xfff1d6, test ? 2.1 : favela ? 3.2 : 1.6);
    sun.position.set(test ? 38 : favela ? -70 : 30, test ? 62 : favela ? 46 : 60, test ? 26 : favela ? 45 : 20); sun.castShadow = true;
    Object.assign(sun.shadow.camera, test
      ? { left: -58, right: 58, top: 58, bottom: -58, near: 1, far: 190 }   // arena de 96 x 96 m
      : favela
        ? { left: -115, right: 115, top: 105, bottom: -105, near: 1, far: 280 }   // 200 x 155 m
        : celeiro
          ? { left: -50, right: 50, top: 50, bottom: -50, near: 1, far: 170 }   // mapa maior: 50 x 86 m
          : { left: -48, right: 48, top: 36, bottom: -36, near: 1, far: 140 });
    sun.shadow.bias = -.0005; sun.shadow.normalBias = .03; s.add(sun); this._applyQuality();
    this.mapData = buildMapData(mapId);
    this.mapBuilder = new MapBuilder(s); this.mapBuilder.build(this.mapData, this.world);
    this.nav = new Navigation(this.world, this.mapData.bounds, this.mapData.navSeed || this.mapData.spawns.attackers[0], this.mapData.navCell || 1, this.mapData.floorAt || null);
    this._addMapModel();
    if (favela) this._addFavelaLights();
  }

  /** Luzes quentes dentro dos bares/casas abertas da FAVELA (o GLB não traz luzes). */
  _addFavelaLights() {
    const pts = [
      [-19.0, 2.35, 26.0, 0xffd2a0, 14, 10],   // bar da rua
      [5.6, 5.35, 3.0, 0xffd2a0, 10, 8],       // bar do beco
      [-5.6, 5.35, 3.0, 0xffe0b8, 8, 8],       // sala do beco (t1 esq)
      [-19.0, 5.35, 4.0, 0xffe0b8, 8, 8],      // sala externo 0
      [-9.0, 2.35, 26.45, 0xffe0b8, 8, 8],     // casa da rua 1
      // as outras casas entráveis: todas com luz própria (o GLB não traz luzes)
      [-5.6, 8.35, -8.8, 0xffe0b8, 8, 8],      // beco t2 esq
      [5.6, 8.35, -8.8, 0xffe0b8, 8, 8],       // beco t2 dir
      [20.2, 5.35, 4.2, 0xffe0b8, 8, 8],       // externo 1
      [-18.2, 8.35, -7.6, 0xffe0b8, 8, 8],     // externo 2
      [-19.4, 11.35, -18.6, 0xffe0b8, 8, 8],   // externo 4
      [18.4, 11.35, -19.2, 0xffe0b8, 8, 8],    // externo 5
      [10.0, 2.49, 25.72, 0xffe0b8, 8, 8],     // casa da rua 2
    ];
    for (const [x, y, z, color, intensity, dist] of pts) {
      const L = new THREE.PointLight(color, intensity, dist, 2);
      L.position.set(x, y, z); this.scene.add(L);
    }
  }

  /** Treino: stand de tiro fechado (FBX). Luz de dentro da sala (o teto tapa qualquer "sol" de fora). */
  _buildRange() {
    const s = this.scene;
    this.renderer.toneMappingExposure = 1.05;
    s.background = new THREE.Color(0x1a1f24); s.fog = null;
    s.add(new THREE.HemisphereLight(0xf4f6ff, 0x5a5650, 1.25));
    s.add(new THREE.AmbientLight(0xffffff, .45));
    const sun = this.sun = new THREE.DirectionalLight(0xfff6ea, 1.25);   // luz principal: das luminárias, um pouco atrás de quem atira
    sun.position.set(2.5, 2.85, -6.5); sun.target.position.set(-1, 0, 6); s.add(sun.target); sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: .1, far: 30 });
    sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; s.add(sun); this._applyQuality();
    const fill = new THREE.DirectionalLight(0xdfe8ff, .5); fill.position.set(-3, 2.8, 6); s.add(fill);   // contra-luz do fundo (os bots não ficam pretos)
    this.mapData = buildRangeData();
    this.mapBuilder = new MapBuilder(s); this.mapBuilder.build(this.mapData, this.world);
    this.nav = new Navigation(this.world, this.mapData.bounds, this.mapData.navSeed, this.mapData.navCell || .5);
    const m = this.assets.range; if (m) this.scene.add(m);
  }

  /** Modelo 3D do mapa (GLB). O piso real do arquivo fica em y0; desloca para o piso ficar em y=0. */
  _addMapModel() {
    if (this.mapData.visual === 'celeiro') {   // CELEIRO: visual montado por CeleiroMap.js (geometria própria + GLBs)
      const cel = getCeleiro();
      cel.group.userData.asset = true;   // o grupo é preservado no stop(), como os modelos de assets
      this.scene.add(cel.group);
      return;
    }
    const mapId = this.config?.mapId || 'warehouse';
    if (!this.mapData.glb) return;   // mapa montado por caixas (CAMPO DE TESTES): não há GLB para somar
    const m = mapId === 'warehouse' ? (this.assets.maps?.warehouse || this.assets.map) : this.assets.maps?.[mapId];
    if (!m) {
      if (mapId !== 'warehouse') console.error(`Mapa ${mapId}: GLB não carregado (assets.loadMap antes de game.start).`);
      return;
    }
    m.position.set(0, -(this.mapData.y0 || 0), 0);
    if (!m.userData.prepared) {
      m.updateMatrixWorld(true); const box = new THREE.Box3();
      m.traverse(o => {
        if (!o.isMesh) return;
        box.setFromObject(o);
        o.receiveShadow = true;
        o.castShadow = box.min.y - (this.mapData.y0 || 0) < 5;   // telhado não projeta sombra (senão o galpão fica todo escuro)
        for (const mat of [].concat(o.material)) { mat.side = THREE.DoubleSide; if (mat.map) mat.map.anisotropy = 4; }   // o piso do arquivo está com a face virada para baixo
      });
      m.userData.prepared = true;
    }
    this.scene.add(m);
  }

  /** Personagem do jogador em 3ª pessoa. Na Favela: Polícia = soldado/militar (escolha da mochila); Bandido = mascarado/Thug 2. */
  _makeAvatar() {
    if (!this.assets.ready) return;
    let skin = this.assets.chars[this.loadout?.skin] ? this.loadout.skin : 'izzy';   // skin escolhida na mochila (qualquer personagem carregado)
    if (!this.assets.chars[skin]) skin = 'izzy';
    this.avatarSkin = skin;
    const { obj, clips } = this.assets.instance(skin);
    obj.scale.setScalar(this.assets.modelScale(skin));
    this.avatar = obj; this.scene.add(obj);
    // sombra de contato: o shadow map de 230 m não desenha o pé
    if (this._blob) { this._blob.removeFromParent(); this._blob.material?.dispose(); this._blob = null; }
    this._blob = blobShadow(1.2, .40); this.scene.add(this._blob);
    this.anim = new CharacterAnimator(obj, clips, { free: true });
    this.weapons.onAction = (type, w, extra) => {
      if (type === 'shot') {
        this.player.faceCamera?.(); this.anim.fire(this.player.crouch, WEAPONS[w.id]?.kind === 'Pistola');
        this.held.muzzleFlash(!!w.auto, !!(this.weapons.scoped && w.ads)); this.held.shotKick(!!this.weapons.scoped);
        // cápsula saindo do ejector (só com o avatar visível; na 1ª pessoa o viewmodel cuida da arma)
        if (!this.player.firstPerson && !this.player.fp && this.held.cur) {
          const k = WEAPONS[w.id]?.kind, sc = k === 'Pistola' ? .7 : k === 'Escopeta' ? 1.25 : 1;
          this.held.cur.localToWorld(_ejP.set(-.032, .012, .012)); this.held.cur.getWorldQuaternion(_ejQ);
          this.weapons.fx.eject(_ejP, _ejQ, sc);
        }
        this.fpv?.shot(w);
      }
      else if (type === 'melee') { this.player.faceCamera?.(); this.anim.hit(); this.fpv?.melee(); }
      else if (type === 'reload') this.anim.reload(extra, this.player.crouch);
      this.online?.localAction(type, w, extra);   // online: os amigos veem a animação e ouvem o som
    };
    this.held = new HeldWeapon(obj, this.assets.weapons, skin, { flashLight: true, skins: true }); this.held.attachTo(this.scene);
    this.anim.withPose('fire', () => this.held.calibrate());   // mede a pegada da arma na pose de mira
    this._head = null; obj.traverse(n => { if (n.isBone && /Head$/.test(n.name)) this._head = n; });
    // 1ª pessoa (tecla V): braços e arma do Lab desenhados por cima do mapa
    this.fpv?.dispose(); this.fpv = new FirstPersonView(this.assets, skin);
    // viewmodel novo da pistola (carrega em segundo plano; quando chegar, a pistola passa a usar ele na 1ª pessoa)
    // pacotes de 1ª pessoa (braços DO PERSONAGEM escolhido): a FirstPersonView pede quando a arma aparece; enquanto carrega, a arma não aparece
    const fpvNow = this.fpv;
    fpvNow.loadVM = wid => { const kit = vmFor(wid).kit;
      (wid === 'pistol' ? this.assets.loadPistolKit(kit, skin) : this.assets.loadKit(kit, skin))
        .then(rig => { if (this.fpv === fpvNow) fpvNow.setVM(wid, rig, kit); }).catch(() => {}).finally(() => fpvNow.vmPending.delete(wid)); };
    for (const w of this.weapons.loadout) if (VM_KIT[w]) { (fpvNow._vmPedido ??= new Set()).add(w); fpvNow.vmPending.add(w); fpvNow.loadVM(w); }
    // kits com os braços DO PERSONAGEM escolhido (gerados por _fonte/bracos/gerar_todos.py para cada personagem)
    // cano para o CAMINHO do tiro: só quando a arma está de verdade no mapa (3ª pessoa, ou mira pela arma na 1ª pessoa)
    this.weapons.muzzle = () => { if (this.player.fp || !this.held.holder.visible || !this.held.cur) return null; return this.held.muzzleWorld; };
    // cano para o RASTRO: na 1ª pessoa os braços são desenhados por cima (outra cena), então o rastro começa
    // no ponto do mapa que aparece exatamente em cima do cano dos braços na tela
    this.weapons.visualMuzzle = () => (this.player.firstPerson && this.showVM && this.fpv) ? this.fpv.muzzleInWorld(this.camera, AIM.fpMuzzleDepth) : null;
  }
  /** CAMPO DE TESTES: manequim no palco com a arma na mão, para ver cada animação sem mexer no jogador. */
  _makeTestDummy() {
    if (!this.assets.ready) return;
    const { obj, clips } = this.assets.instance('izzy');
    obj.scale.setScalar(this.assets.modelScale('izzy'));
    obj.position.set(0, .3, 5); obj.rotation.y = 0;   // de frente para o spawn (o modelo Mixamo olha para +z)
    this.scene.add(obj);
    const anim = new CharacterAnimator(obj, clips);
    const held = new HeldWeapon(obj, this.assets.weapons, 'izzy', { skins: false });
    held.attachTo(this.scene); held.set('rifle');
    anim.withPose('fire', () => held.calibrate());   // mesma pegada do jogador
    const blob = blobShadow(1.1, .36); blob.position.set(0, .315, 5); this.scene.add(blob);
    this.testDummy = { obj, clips, anim, held, blob, mixer: anim.mixer, clip: 'idle', playing: true, speed: 1, weapon: 'rifle', showWeapon: true };
    this.testDummyPlay('idle');
  }

  /** Toca um clipe inteiro no manequim (sem state machine). */
  testDummyPlay(name) {
    const d = this.testDummy; if (!d) return;
    const clip = d.clips[name] || d.clips.idle; if (!clip) return;
    d.mixer?.stopAllAction();
    const a = d.action = d.mixer.clipAction(clip);
    a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.setEffectiveTimeScale(1);
    const once = /death|jump|turn|vault/.test(name);
    a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity); a.clampWhenFinished = once;
    a.play(); d.clip = name; d.playing = true;
    if (d.held) d.held.scene = sceneOf(name, '');
  }
  /** Move o manequim para a frente e à direita do jogador (visível na 3ª pessoa, sem sumir atrás do corpo). */
  testDummyFront() {
    const d = this.testDummy, p = this.player; if (!d || !p) return;
    const yaw = p.bodyYaw ?? p.yaw, fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
    const x = p.pos.x + fx * 3.6 + rx * 1.5, z = p.pos.z + fz * 3.6 + rz * 1.5;
    d.obj.position.set(x, p.pos.y, z); d.obj.rotation.y = yaw - .35; d.blob.position.set(x, p.pos.y + .015, z);
  }
  testDummyUpdate(dt) {
    const d = this.testDummy; if (!d) return;
    d.mixer.update(dt * d.speed);
    applyPose(d.obj, d.clip, 'izzy');   // ajustes do Pose Lab por animação
    d.obj.updateMatrixWorld(true);
    d.blob.position.set(d.obj.position.x, d.obj.position.y + .015, d.obj.position.z);
    // na morte a arma some (igual ao jogador); antes ela ficava "deitada" junto com o corpo
    const deadClip = /^(death|crouch_death)$/.test(d.clip);
    if (d.showWeapon && !deadClip) {
      d.held.scene = sceneOf(d.clip, '');
      d.held.pose = poseOf(d.clip, 'izzy');
      d.held.update(true, null, dt);
      d.held.leftHandIK(!/knife|karambit|faca2/.test(d.weapon), dt);
    } else d.held.update(false, null, dt);
  }
  testDummyWeapon(id) {
    const d = this.testDummy; if (!d) return;
    d.weapon = id || 'rifle'; d.showWeapon = !!id;
    d.held.set(d.weapon); d.held.snap = true; d.held.scene = sceneOf(d.clip, '');
  }
  testDummyDispose() {
    const d = this.testDummy; if (!d) return;
    d.mixer.stopAllAction(); d.anim.dispose(); d.held.dispose();
    d.obj.removeFromParent(); d.blob.removeFromParent(); d.blob.material?.dispose();
    this.testDummy = null;
  }

  _updateAvatar(dt) {
    const a = this.avatar, p = this.player; if (!a) return;
    const w = this.weapons.hud();
    const isPistol = WEAPONS[w.id]?.kind === 'Pistola';
    if (w.aiming && !p.dead) this.anim.aimHold(p.crouch, isPistol);
    // as animações de fuzil giram o corpo; quando a pose é de mira, o corpo gira até o cano apontar para a mira
    this.aimFix ??= { yaw: 0, pitch: 0 };
    const fix = this.aimFix, aimPose = this.anim.aiming && !w.melee && !p.dead;
    if (aimPose) {
      const e = this.held.aimError(p.yaw, p.pitch);
      const dz = v => Math.abs(v) < .035 ? 0 : v - Math.sign(v) * .035;   // zona morta: sem ela a correção "escorrega" devagar
      if (e) { e.yaw = dz(e.yaw); e.pitch = dz(e.pitch); const k = Math.min(1, dt * 10); fix.yaw = THREE.MathUtils.clamp(fix.yaw + THREE.MathUtils.clamp(e.yaw, -.6, .6) * k, -1.3, 1.3); fix.pitch = THREE.MathUtils.clamp(fix.pitch + THREE.MathUtils.clamp(e.pitch, -.5, .5) * k * .7, -.8, .8); }
    } else { const k = Math.exp(-dt * 5); fix.yaw *= k; fix.pitch *= k; }
    a.position.copy(p.pos); a.rotation.y = (p.bodyYaw ?? p.yaw) + Math.PI + fix.yaw;   // modelo Mixamo olha para +z; corpo independente da câmera
    if (p.vault) { a.rotation.y = p.vault.yaw + Math.PI; fix.yaw = 0; }   // salto por cima: o corpo vai na direção do salto
    if (this._blob) {
      // no ar a sombra fica no último piso e encolhe; no chão acompanha os pés
      const air = Math.max(0, p.pos.y - (p.lastGroundY ?? p.pos.y));
      this._blob.position.set(p.pos.x, (p.lastGroundY ?? p.pos.y) + .015, p.pos.z);
      const k = Math.max(.5, 1 - air * .28);
      this._blob.scale.setScalar(k);
      this._blob.material.opacity = .40 * Math.max(.35, 1 - air * .35);
      this._blob.visible = !p.dead || this.deadT < .6;
    }
    this.anim.update(dt, { speed: p.speed, fwd: p.localVel.fwd, side: p.localVel.side, crouch: p.crouch, air: !p.grounded,
      melee: w.melee, pistol: isPistol, aiming: !!w.aiming, dead: p.dead, deadCrouch: p.crouch, vault: p.vault, pitch: p.dead ? 0 : (aimPose ? fix.pitch : p.pitch * .5) });
    // golpe de faca em 3ª pessoa: o MESMO arco procedural do braço da 1ª pessoa
    // (KnifeSlash), aplicado por cima da locomoção. Não usa clipe `knife_*`;
    // o mixer reescreve os ossos todo quadro e o arco é reaplicado em seguida.
    if (w.melee && this.weapons.meleeT != null && !p.dead && !p.fp && !p.firstPerson)
      applyKnifeSlash(a, Math.min(1, this.weapons.meleeT / KNIFE_SLASH.dur));
    // arma na mão (some na troca de arma, no meio da animação de troca)
    const nadeEq = !!this.nades?.equipped;
    this.held.set(nadeEq || (w.state === 'switch' && w.pending) ? null : w.id);   // granada na mão: a arma some
    // mira pela arma: segue o p.aim (que entra e SAI suave); antes zerava num quadro ao soltar o botão e a arma pulava da mira para a mão
    const adsK = WEAPONS[w.id]?.ads && !p.dead ? Math.min(1, p.aim * 1.25) : 0;
    setScopeCut(w.id, adsK > .9);   // luneta aberta por dentro só com a mira pela arma assentada
    this.held.scene = this.anim.scene;   // ajuste da arma na mão salvo no Lab para a cena atual
    this.held.pose = poseOf(this.anim.poseName, 'izzy');   // ajustes do Pose Lab para a animação visível (mira/tiro mandam)
    const fp1 = p.firstPerson;   // 1ª pessoa: o corpo some do mapa; a arma do mapa só aparece na mira pela arma (botão direito)
    // locomoção sem mirar: fuzil a tiracolo e mãos livres, como no Terminal War (o pacote de corrida é de mãos vazias)
    const kind = WEAPONS[w.id]?.kind;
    this.held.slung = !p.dead && !p.fp && !fp1 && !w.aiming && w.state === 'ready' && !w.melee && !nadeEq
      && ['Fuzil', 'Submetralhadora', 'Sniper', 'Escopeta'].includes(kind) && p.grounded && p.speed > 3.2
      && !this.weapons.fireDown;
    // mira em 3ª pessoa (igual ao Terminal War): a arma fica na mão, o corpo continua visível e a câmera
    // desliza para o ombro com zoom de FOV — antes a arma era colada à câmera e o avatar sumia no ADS
    // pistola: estende os dois braços (o clipe do pacote é "low ready", com as mãos no queixo)
    this.held.aimArm = isPistol && !!w.aiming && !p.dead && !fp1 && w.state === 'ready' && !nadeEq;
    // fuzil na mira em 3ª pessoa: sobe a mão direita até o ombro (o clipe do Mixamo deixa a arma no peito)
    this.held.aimRifle = !isPistol && ['Fuzil', 'Submetralhadora', 'Sniper', 'Escopeta'].includes(kind)
      && !!w.aiming && !p.dead && !fp1 && w.state === 'ready' && !nadeEq;
    this.player.aimSideMul = isPistol ? 1.6 : 1;   // frame 0049: câmera bem mais lateral na pistola
    this.held.update(!p.fp && !p.dead && !fp1, null, dt);
    this.held.leftHandIK(!p.dead && !p.fp && !fp1 && !this.held.slung && w.state !== 'reload' && w.state !== 'switch' && !w.melee && !nadeEq, dt,
      isPistol && w.aiming ? AIM_POLE : null);
    a.visible = !p.fp && !fp1;
    this.showVM = fp1 && !p.fp && !!this.fpv;
    if (this.fpv && fp1) this.fpv.update(dt, { wid: w.id, switchK: nadeEq ? 1 : w.switchK, switchIn: nadeEq ? false : w.switchIn, speed: p.grounded ? p.speed : Math.min(p.speed, 2), air: !p.grounded,
      reloading: w.state === 'reload', reloadP: w.reloadP, mag: w.mag, aiming: !!w.aiming, reloadTime: WEAPONS[w.id]?.reload, reloadTotal: w.reloadTotal, adsK });
    // na mira em 3ª pessoa a cabeça continua (a câmera fica atrás do ombro, não dentro do personagem)
  }
  /** Posição da arma na mira pela arma: o centro da mira (holográfico) fica bem na frente da câmera, alinhado ao centro da tela. */
  _ads(id, k) {
    const c = this.camera, cfg = WEAPON_MODELS[id]?.ads || {}, sc = cfg.sight ? { x: 0, ...cfg.sight } : this.held.cur?.userData.sightC;
    this._adsQ ??= new THREE.Quaternion(); this._adsP ??= new THREE.Vector3(); this._adsV ??= new THREE.Vector3();
    const q = this._adsQ.copy(c.quaternion).multiply(new THREE.Quaternion(0, 1, 0, 0));   // arma: +z = frente da câmera
    const target = this._adsP.set(0, cfg.up ?? 0, -(cfg.back ?? .17)).applyQuaternion(c.quaternion).add(c.position);
    if (sc) target.sub(this._adsV.set(sc.x + (cfg.dx ?? 0), sc.y + (cfg.dy ?? 0), sc.z).applyQuaternion(q));
    // recuo: a câmera inteira sobe (player.recoil) e a arma vai junto, presa à câmera: a mira continua no centro
    return { pos: target, quat: q, k };
  }

  _frame() {
    if (!this.running) return;
    this._raf = requestAnimationFrame(() => this._frame());
    const dt = Math.min(this.clock.getDelta(), .1);
    this.online?.update(dt);
    if (!this.paused) {
      let left = dt; while (left > 1e-6) { const d = Math.min(STEP, left); this.player.update(d); left -= d; }
      this.weapons.update(dt);
      this._updateAvatar(dt);
      this.testDummyUpdate(dt);
      // granada DEPOIS do avatar: a mão do arremesso é lida do osso já animado.
      // Antes ela usava o quadro anterior e, com dt grande (headless), a granada
      // aparecia flutuando longe da mão no meio do arremesso.
      this.nades?.update(dt);
      this.bots?.update(dt);
      this.range?.update(dt);
      if (this.player.dead && (this.deadT -= dt) <= 0) this._respawnPlayer();
      this.time += dt;
    }
    if (this.player) this.player.firstPerson = !!this.settings.firstPerson && !this.player.dead;
    this.nades?.applyShake(this.camera);
    ensureWeaponEnv(this.renderer);
    this.renderer.render(this.scene, this.camera);
    if (this.showVM && this.player?.firstPerson) this.fpv.render(this.renderer, this.camera.aspect, this.camera.fov);   // braços e arma por cima
    this._fpsT += dt; this._fpsN++;
    if (this._fpsT >= .5) { this.fps = Math.round(this._fpsN / this._fpsT); this._fpsT = 0; this._fpsN = 0; }
    const p = this.player;
    this.hooks.onFrame?.({ fps: this.fps, time: this.time, health: Math.round(p.health), speed: p.speed, crouch: p.crouch, grounded: p.grounded,
      x: p.pos.x, z: p.pos.z, yaw: p.bodyYaw ?? p.yaw, weapon: this.weapons.hud(), nade: this.nades?.hud(), deadIn: p.dead ? Math.max(0, this.deadT) : 0,
      score: this.bots?.scores.player || this.online?.myScore });
  }
}
