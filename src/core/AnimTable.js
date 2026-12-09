/**
 * Nomes amigáveis das animações NOVAS (GLB do Mixamo) e a velocidade em que cada
 * locomoção foi gravada. Não há mais arquivos FBX antigos: os clipes vêm dentro
 * de assets/characters/game/man_game_anim.glb.
 */
export const ANIMS = {
  idle: 'Idle (fuzil)', fire: 'Mira', crouch_fire: 'Mira agachado',
  walk_f: 'Andar', walk_b: 'Andar para trás', walk_l: 'Andar esquerda', walk_r: 'Andar direita',
  walk_fl: 'Andar frente-esquerda', walk_fr: 'Andar frente-direita', walk_bl: 'Andar trás-esquerda', walk_br: 'Andar trás-direita',
  run_f: 'Correr', run_b: 'Correr para trás', run_l: 'Correr esquerda', run_r: 'Correr direita',
  run_fl: 'Correr frente-esquerda', run_fr: 'Correr frente-direita', run_bl: 'Correr trás-esquerda', run_br: 'Correr trás-direita',
  sprint_f: 'Sprint', sprint_b: 'Sprint para trás', sprint_l: 'Sprint esquerda', sprint_r: 'Sprint direita',
  crouch_idle: 'Agachado', crouch_f: 'Agachado andando', crouch_b: 'Agachado para trás',
  crouch_l: 'Agachado esquerda', crouch_r: 'Agachado direita',
  jump: 'Pulo', jump_run: 'Pulo correndo', death: 'Morte', crouch_death: 'Morte agachado',
  turn_l: 'Giro 90° esquerda', turn_r: 'Giro 90° direita'
};

/** Velocidade (m/s) de referência de cada clipe; o animador ajusta o timeScale pela velocidade real. */
export const AUTHORED = {
  walk_f: 1.7, walk_b: 1.7, walk_l: 1.7, walk_r: 1.7, walk_fl: 1.7, walk_fr: 1.7, walk_bl: 1.7, walk_br: 1.7,
  // cadência medida no Terminal War (frames): corrida ~0,65 s/ciclo e sprint ~0,42 s/ciclo.
  // Os clipes Mixamo têm ~1 s; tocar mais rápido acerta a passada e reduz o pé deslizando.
  run_f: 3.2, run_b: 3.2, run_l: 3.2, run_r: 3.2, run_fl: 3.2, run_fr: 3.2, run_bl: 3.2, run_br: 3.2,
  sprint_f: 3.2, sprint_b: 3.2, sprint_l: 3.2, sprint_r: 3.2, sprint_fl: 3.2, sprint_fr: 3.2, sprint_bl: 3.2, sprint_br: 3.2,
  // pacote da pistola: mesma cadência da referência (o clipe do Mixamo também tem ~1 s)
  pistol_run_f: 3.2, pistol_run_b: 3.2, pistol_run_l: 3.2, pistol_run_r: 3.2,
  pistol_run_fl: 3.2, pistol_run_fr: 3.2, pistol_run_bl: 3.2, pistol_run_br: 3.2,
  pistol_walk_f: 1.7, pistol_walk_b: 1.7, pistol_walk_l: 1.7, pistol_walk_r: 1.7,
  pistol_walk_fl: 1.7, pistol_walk_fr: 1.7, pistol_walk_bl: 1.7, pistol_walk_br: 1.7,
  crouch_f: 1.8, crouch_b: 1.8, crouch_l: 1.8, crouch_r: 1.8, crouch_fl: 1.8, crouch_fr: 1.8, crouch_bl: 1.8, crouch_br: 1.8
};
