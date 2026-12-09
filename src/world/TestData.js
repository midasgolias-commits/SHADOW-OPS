/**
 * CAMPO DE TESTES (arena estilo "test map" da Unreal): dados puros, sem Three.js.
 * Um mapa reto, claro e medido para conferir TUDO o que é animação e zumbi:
 *  - área A: palco do manequim (animações + arma na mão);
 *  - área B: pátio dos zumbis (dano, reação, perseguição);
 *  - área C: percurso (agachar, pular, vault, escadas, plataformas, cobertura);
 *  - faixa de distância no oeste (10/20/30 m) para testar tiro.
 * Eixos do jogo: x leste, z sul, y cima. Yaw 0 olha para -z. Piso em y=0.
 */

const boxes = [];
/** Caixa com material (o MapBuilder desenha e adiciona a colisão). */
const box = (x0, y0, z0, x1, y1, z1, mat = 'concrete', kind) =>
  boxes.push({ min: { x: x0, y: y0, z: z0 }, max: { x: x1, y: y1, z: z1 }, mat, ...(kind ? { kind } : {}) });
/** Faixa pintada no piso (2 cm: sobe sozinho, não bloqueia). */
const strip = (x0, z0, x1, z1, mat = 'paintedMetal') => box(x0, .002, z0, x1, .022, z1, mat, 'floor');
/** Escada reta: n degraus de `rise` subindo no eixo +z (a partir de z0). */
const stairsZ = (x0, x1, z0, n, rise, depth, mat = 'concrete') => {
  for (let i = 0; i < n; i++) box(x0, 0, z0 + i * depth, x1, rise * (i + 1), z0 + (i + 1) * depth, mat);
};
/** Escada reta descendo no eixo +x (a partir de x0, topo em top). */
const stairsXDown = (x0, z0, z1, n, top, width, mat = 'concrete') => {
  for (let i = 0; i < n; i++) box(x0 + i * width, 0, z0, x0 + (i + 1) * width, top - (top / n) * i, z1, mat);
};

/* ---------- piso, limites e céu aberto ---------- */
box(-48, -.4, -48, 48, 0, 48, 'grid', 'floor');                 // piso quadriculado (1 m)
box(-48, 0, -48, 48, 6, -47.4, 'concrete');                     // paredes: seguram tudo dentro
box(-48, 0, 47.4, 48, 6, 48, 'concrete');
box(-48, 0, -48, -47.4, 6, 48, 'concrete');
box(47.4, 0, -48, 48, 6, 48, 'concrete');

/* ---------- A: PALCO DO MANEQUIM (spawn do jogador em 0,16 olhando para -z) ---------- */
box(-6, 0, 2, 6, .3, 8, 'asphalt');                             // palco 12 x 6 m, 30 cm
strip(-8, 0, -7.6, 10); strip(7.6, 0, 8, 10);                   // zebra amarela em volta
strip(-8, 0, 8, .4); strip(-8, 9.6, 8, 10);
box(-4, 0, 12, 4, .1, 20, 'concrete', 'floor');                 // pad do spawn
strip(-4, 12, 4, 12.4, 'containerBlue'); strip(-4, 19.6, 4, 20, 'containerBlue');
strip(-4.4, 12, -4, 20, 'containerBlue'); strip(4, 12, 4.4, 20, 'containerBlue');

/* ---------- C: PERCURSO (leste) ---------- */
// vault: dois muros de alturas diferentes
box(12, 0, 10, 16, 1.05, 10.5, 'hazard');
box(12, 0, 14, 12.5, 1.25, 18, 'hazard');
strip(11.6, 9.6, 16.4, 10); strip(11.6, 10.5, 16.4, 10.9);
// escada (6 x 25 cm) até uma plataforma de 1,5 m; desce do outro lado
stairsZ(16, 20, 22, 6, .25, .6);
box(16, 0, 25.6, 24, 1.5, 31, 'concrete');
stairsXDown(24, 25.6, 31, 6, 1.5, .6);
strip(16, 21.6, 20, 22, 'paintedMetal');
// túnel de agachar (vão de 1,25 m)
box(30, 0, 12, 30.5, 1.9, 20, 'concrete');
box(34, 0, 12, 34.5, 1.9, 20, 'concrete');
box(30, 1.25, 12, 34.5, 1.55, 20, 'concrete');
// plataformas de pulo (0,5 / 1,0 / 1,5 m) e viga de equilíbrio
box(-2, 0, 26, 1, .5, 29, 'containerGreen');
box(3, 0, 26, 6, 1, 29, 'containerBlue');
box(8, 0, 26, 11, 1.5, 29, 'containerRed');
box(-8, .35, 33, 8, .55, 33.6, 'metal');
box(-8, 0, 32.6, -7.4, .35, 33.6, 'metal'); box(7.4, 0, 32.6, 8, .35, 33.6, 'metal');
// caixotes de cobertura
for (const [x, z] of [[9, 6], [10.4, 6], [9.7, 7.4], [26, 12], [27.4, 12], [26.7, 13.4], [38, 26], [39.4, 26], [38.7, 27.4]])
  box(x, 0, z, x + 1.2, 1.2, z + 1.2, 'crate');
box(34, 0, 4, 40, 2.6, 8, 'containerBlue');
box(34, 0, 38, 40, 2.6, 42, 'containerRed');

/* ---------- B: PÁTIO DOS ZUMBIS (norte) ---------- */
// plataforma segura de 2,2 m com escada no lado sul
box(-12, 0, -30, -4, 2.2, -22, 'concrete');
for (let i = 0; i < 8; i++) box(-12, 0, -22 + i * .8, -8, 2.2 - i * .275, -22 + (i + 1) * .8, 'concrete');
strip(-12.4, -30, -3.6, -21.6, 'containerRed');
// coberturas espalhadas
for (const [x, z] of [[-20, -20], [-18.6, -20], [-16.8, -26], [8, -30], [9.4, -30], [20, -18], [21.4, -18], [-26, -14], [-24.6, -14], [22, -34], [23.4, -34]])
  box(x, 0, z, x + 1.2, 1.2, z + 1.2, 'crate');
box(-34, 0, -40, -28, 2.6, -34, 'containerRed');
box(28, 0, -40, 34, 2.6, -34, 'containerGreen');
box(-2, 0, -36, 2, 1.1, -35.2, 'paintedMetal');   // mureta de tiro
box(-40, 0, -12, -34, 2.4, -6, 'containerBlue');

/* ---------- faixa de distância (oeste): linhas a cada 10 m ---------- */
strip(-44, 8, -26, 8.4, 'containerBlue');
strip(-44, 18, -26, 18.4, 'containerBlue');
strip(-44, 28, -26, 28.4, 'containerBlue');
box(-44, 0, 38, -26, .9, 38.6, 'paintedMetal');  // bancada/linha de tiro

/* ---------- detalhes que ajudam a ler o espaço ---------- */
box(-46, 0, 44, -42, 3, 47, 'containerGreen');
box(42, 0, 44, 46, 3, 47, 'containerRed');
box(-46, 0, -46, -42, 3, -43, 'containerBlue');
box(42, 0, -46, 46, 3, -43, 'containerGreen');

const dm = [
  { x: 0, z: 16, yaw: 0 },        // jogador: olha para o palco (-z)
  { x: -18, z: -20 }, { x: 18, z: -20 }, { x: -28, z: -32 }, { x: 28, z: -32 },
  { x: -6, z: -38 }, { x: 6, z: -38 }, { x: -34, z: -8 }, { x: 34, z: -8 },
  { x: -24, z: -40 }, { x: 24, z: -40 }, { x: 0, z: -44 }, { x: -14, z: 34 }, { x: 14, z: 34 }
];

export const TEST = {
  name: 'CAMPO DE TESTES',
  y0: 0, navCell: .75, navSeed: { x: 0, z: 16 },
  bounds: { minX: -47, maxX: 47, minZ: -47, maxZ: 47 },
  boxes,
  sites: [
    { id: 'A', x: 0, z: 5, w: 10, d: 6 },
    { id: 'B', x: -8, z: -26, w: 8, d: 6 },
    { id: 'C', x: 20, z: 20, w: 8, d: 6 }
  ],
  labels: [],
  zones: [],
  spawns: { attackers: dm, defenders: dm, dm }
};
