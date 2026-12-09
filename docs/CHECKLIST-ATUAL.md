# CHECKLIST ATUAL — SHADOW OPS

> Atualizado em 06/12/2026 — **revisão J** (não publicada).
> Projeto: `C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS`

## Revisão J — estado final

### Mapa J5 (acabamento sobre a I)
- [x] **Céu encoberto frio**, costa oeste com **3 fileiras de casas**, montanha NW **subdividida**, barrancos e vegetação de encosta; as 4 torres altas da rua saíram.
- [x] 25 vistas 1600×900 em `renders/favela/views_J/` + `_browser_J.png`; praça/fonte, Cristo e beco continuam os da I.
- [x] Orçamento: **37,4 MB / 301.560 tris / 96 draws / 96 materiais / 198 nós**; STATS **10.637 boxes / 317.552 tris / 15 casas / 103 props / 361 casas de fundo**; **2.948 colliders**; QA **36 PASS / 0 WARN / 0 FAIL**; audit `doors: 70`, `doors_declared: 68`.
- [x] **GLB servido = snapshot:** `favela.glb` = `favela_test.glb` = SHA-256 `6755841A0158726F90DA3A634ED6F7F0B706B65B8AB9FDB9D547E522208BB911` (**39.253.408 B**); o freeze grava `served_glb.matches_snapshot`.

### Bloqueadores da I — fechados na J
- [x] **I-01** build: o GLB servido é o do snapshot (hash acima).
- [x] **I-02 hitmarker:** `Game._hitmark` é a fonte única (260/420 ms); o X aparece no peito do bot em `feedback_J/fb_4_hitmarker.png` (Echo 68 HP, zona corpo); `main.js` só toca o som.
- [x] **I-03 decal:** 3 tiros reais agrupados; 3 decals em `fb_5_decal`, com `#cross` e `#hitmark` escondidos e câmera a 2,5 m.
- [x] **I-04 recuo:** 3 tiros sem ADS somam **0,0165 rad (~15 px em 900p)** em `fb_2_recoil`; rampa `.011 / .1` do jogo.
- [x] **I-05 faca:** offsets de 3ª pessoa zerados em `grips.json`, `curl: 1`, `wrist: [0,90,0]`; faca na mão em `orbit_J/9_faca` e arco procedural em `anim_J/*/7_knife`.
- [x] **ADS:** `fb_3_ads` com a mira holográfica centrada, corpo escondido e fov 17.
- [x] **Granada:** fumaça em 0,4/1,2/2,6 s, detritos com material, scorch irregular e voo em 3/4 no urban.
- [x] **Câmera:** 1,35–6 m, colisão de parede enquadrada de lado (`camDist 1,92`), faca/pistola/granada na mão, FP→3ª com avatar e sem viewmodel.
- [x] **Animações:** 5 skins × 14 stills, `errors []`, `failed []`; walk 4,94 m/s e corrida 7,22 m/s; fases A/B/C do soldado e do military recapturadas.
- [x] Evidências em `renders/favela/anim_J/`, `chars_J/`, `throw_J/`, `throw_urban_J/`, `grenade_J/`, `orbit_J/`, `feedback_J/`; snapshot `renders/favela/critique_J/`.

## Revisão I — estado anterior

### Mapa Favela (acabamento I sobre R1 + A-01)
- [x] **Praça/fonte:** fonte em 3 níveis (raio 2,70 m), água escura e fosca (`rough .85`), sem jatos verticais, sem vaso/planta dentro da bacia.
- [x] **Vegetação da praça:** bananeira em (-10,5; 27) e mangueira em (2,4; 27,7), fora da bacia; crista leste sem bananeiras/palmeiras.
- [x] **Céu:** encoberto frio no `setup_world`; sol (1,0; 0,80; 0,62) energia 3,8; 25 vistas re-renderizadas em `views_I/`.
- [x] **Cristo:** 2.400 tris (era 10.800), `rotation_mode = "XYZ"` antes do yaw; braços abertos e frente para o mirante; ~11% da altura no enquadramento.
- [x] **Rua/T:** rua continua a leste até x=96, com postes/fios e casario recuado 6 m em y≈-18.
- [x] **CB750:** em (-10,2; -18,1), yaw π/2+0,06, separada do Uno; duas rodas e garfo no lugar.
- [x] **Lojas:** coluna central da frente não é mais desenhada; `columns` desconta 1 por loja.
- [x] **Spawn:** 5º defensor em (4; -17,4), acabando com o spawn bloqueado.
- [x] **GLB servido:** `assets/maps/favela.glb` estava no G (SHA `292078EA…`); recopiado do test I10 com `export_game.py`. Agora `favela.glb` = `favela_test.glb` = SHA-256 `E1F5750C18520B27822729D6918ADC47018EEE3CD08EC8CD90D8FDF98F2841BA`.
- [x] Orçamento: **38,5 MB / 317.802 tris / 96 draws / 96 materiais / 198 nós**; STATS 12.563 boxes / 325.475 tris / 15 casas / 360 bg / 2.917 colliders; QA **36 PASS / 0 WARN / 0 FAIL**; audit `doors: 70`, `doors_declared: 68`; 251 janelas.

### Personagens, animações e armas
- [x] 5 skins testadas: soldier, military, thug2, urban e bot (mascarado no set).
- [x] 10 stills por skin, 8 estados, 3 fases reais do ciclo (6%, 40%, 73%), `RUN_PROOF` e `WALK_PROOF` por deslocamento; `CONSOLE_ERRORS []`, `FAILED_REQUESTS []`.
- [x] Ficha de rosto/tronco/corpo das 5 skins em `chars_I/` (15 stills), com sombra de contato e close de materiais.
- [x] Arremesso: soldier com clipe assado (`skinDur .767`) e urban com o compartilhado (`.867`); granada na mão, soltura e close em voo.
- [x] Granada: pausa em **0,2 s de voo** (y=1,54 m), fumaça cinza-média, fogo, detritos, faíscas, marca queimada irregular, luz 260, tremor .12/.18 e dano 140 (5 bots atingidos no teste, com queda por distância).
- [x] Feedback de tiro: clarão, recuo, ADS, hitmarker, impacto e decal na parede (1 decal por tiro).
- [x] Faca: clipes `knife_*` fora do jogo; golpe/dano preservados; locomoção normal.

### Câmera e jogabilidade
- [x] Câmera orbital: zoom livre 1,35–6 m; colisão **encolhe abaixo do mínimo** perto de parede (0,90 m no teste) para não atravessar o tijolo; retorno ao ombro.
- [x] Orbital com pistola, faca e granada; entrar na orbital a partir da 1ª pessoa volta à 3ª com avatar visível e sem viewmodel (`FP_OUT`).
- [x] Sem erros de console nem requests falhando nas baterias I.
- [x] Performance real: 59 FPS na RTX 2060 SUPER; HUD 10–13 FPS é só o SwiftShader do headless.

## Revisão H — estado anterior

### Mapa Favela (R1 + A-01 + acabamento H)
- [x] Beco/escadaria R1: 6 lances × 8 degraus, 2,4 m visíveis, offsets de ±0,30 m, patamares, paredes de tijolo, corrimãos de tubo enferrujado e entulho; sem placas comerciais no beco.
- [x] Fiação A-01: 4 fios por vão, drops para as fachadas, transformador e fiação extra no beco.
- [x] QA Blender: **36 PASS / 0 WARN / 0 FAIL** (`assets/maps/favela/qa.json`).
- [x] Orçamento: **319.512 tris / 96 draw calls / 39,0 MB**; 2.697 colliders; 15 casas; 70/70 portas livres.
- [x] Escadas: 6 lances validados (8 degraus, rise 0,188, run 0,300, maior gap 0,188).
- [x] Navegação: todos os pontos do beco `walkable/reachable`; caminho topo ↔ rua.
- [x] **Spawns da Polícia corrigidos:** 4/5 olhavam para a parede a 3–5 m. Agora as pontas olham para o centro da rua e o spawn central para o beco (24 m livres).
- [x] **Quiosque da praça:** interior procedural (prateleiras, garrafas, balcão, cardápio), cardápio `menu_1` recuado e câmera oficial nova em `render_views.py`.
- [x] **Bar:** janela com interior quente, caixilhos e garrafas; pneus como banda + aro; fios da praça com poste nas duas pontas.
- [x] **Cristo:** `rotation_mode = "XYZ"` antes do yaw; braços abertos e frente para o mirante.
- [x] **CB750:** movida para longe do Uno, roda dianteira e garfo no lugar.
- [x] Renders finais 1600×900 em `renders/favela/views_H/` (25 vistas); snapshot em `renders/favela/critique_H/`.
- [x] Cristo em 10.800 tris (a 180 m do mirante, sem perda visível) para voltar à meta de 320k.

### Personagens e skins
- [x] Polícia: `soldier` (CGTrader — exceção aprovada) e `military` (CC BY).
- [x] Bandidos: `bot`, `thug2` (CC BY) e `urban` (base CC0).
- [x] Skins por time na Favela (att/def) e fotos de menu.
- [x] **Fuzil flutuante do Urban corrigido**: o rig tem os 16 ossos de dedo ~1,1 m fora do punho; o `HeldWeapon` agora ignora dedos fora da mão (`src/weapons/WeaponModels.js`).
- [x] Baterias de animação limpas nas 4 skins (`CONSOLE_ERRORS []`, `FAILED_REQUESTS []`): soldier, military, thug2 e urban.
- [x] Corrida provada por deslocamento (1,44–1,45 m, `run_f`) e três fases do ciclo; clarão do tiro capturado nas 4 skins.

### Animações, armas e efeitos
- [x] Faca: clipes `knife_*` fora do jogo; golpe/dano preservados; `hit()` no-op; locomoção normal.
- [x] `throw` nos 4 skins: soldado/military/thug2 com clipe assado (0,767 s); Urban com o clipe compartilhado (subclip 49–76).
- [x] Granada completa: arremesso, arco/voo ~16 m/s, explosão, luz, **130 FX no close**, fumaça cinza-clara, detritos, tremor, dano 140, som e auto-dano.
- [x] Run/fire/reload/crouch/jump/pistol revisados no visualizador de clipes e em jogo.

### Câmera e jogabilidade
- [x] Câmera orbital em 3ª pessoa (`O`; mouse orbita; roda 1,5–6 m; colisão com paredes a 1,25 m; qualquer ação volta ao ombro).
- [x] Sem erros de console nem requests falhando nos testes.
- [x] Performance real: 59 FPS de média na RTX 2060 SUPER; SwiftShader é só o limite do headless.

## Pendente
- [ ] Rodada final do crítico e do agente de testes da revisão I (em andamento nesta sessão).
- [ ] Commit local; push bloqueado — entrar como `midasgolias-commits`.
- [ ] Nunca publicar `assets/pubg`, `arena` nem o FBX fonte do soldado.

## Evidências
- Mapa: `renders/favela/critique_I/` (25 vistas + MANIFEST + provas), `renders/favela/views_I/` (25 vistas), `renders/favela/testes_I_revisao/` (testador).
- QA: `assets/maps/favela/qa.json`, `audit.json`, `stats_test.json`, `colliders_test.json`.
- Personagens: `renders/favela/anim_I/{soldier,military,thug2,urban,bot}/`; ficha `renders/favela/chars_I/`.
- Arremesso: `renders/favela/throw_I/` (soldier) e `throw_urban_I/` (urban).
- Granada: `renders/favela/grenade_I/`; órbita: `renders/favela/orbit_I/`; tiro: `renders/favela/feedback_I/`.
- Performance: `renders/favela/bench_hw.json`, `bench_sw.json`.
- Docs: `docs/favela/COMPARACAO-VIDEO.md`, `TESTES-2026-12-06-I.md` e `CRITICA-2026-12-06-I.md` (gerados nesta rodada).

## Histórico das tarefas originais (todas concluídas)

- [x] **1. Remover as animações de faca do jogo** — `AnimTable.js` sem `knife_*`; `CharacterAnimator` usa locomoção normal; `hit()` no-op; salto por cima com a parábola de reserva; `CharacterPreview` e `Grips.SCENES.knife` ajustados; faca testada em 1ª e 3ª pessoa.
- [x] **2. Thug 2** — baixado da Sketchfab (CC BY, Dakta.Grower.Nzl) e salvo em `assets/characters/thug2.glb`.
- [x] **3. Thug 2 no lado bandido** — skin alternativa em `Assets.js`, `Loadout.js`, `Game.js`, `BotManager.js`/`Bot.js`; foto de menu; spawn, escala, arma e animações testados.
- [x] **4. Military Tactical Suit** — baixado da Sketchfab (CC BY, DanlyVostok), rig/escala adaptados, skin `military` em `Loadout.js` + `Assets.js` + `Game.js`, foto de menu e testes no time `att`.
- [x] **5. Urban Black Guy** — recriado no Blender a partir da base CC0, 57 ossos (41 do `bot.fbx` + 16 dedos), integrado como `urban`, foto de menu e testes de animação.
- [x] **6. Revisar todas as animações** — bateria no visualizador (`tools/animcheck.html`) e em jogo (`tools/cdp_anim.mjs`) para soldier, military, thug2 e urban; corrida, tiro, recarga, agachamento, pulo, morte e pistola.
- [x] **7. Granada completa** — arremesso com overlay de tronco/braços, física, explosão com luz/fumaça/estilhaços, dano por raio, som, tremor; testada de perto e a 4 m.
- [x] **8. Crítico + agente de testes** — chamados nesta rodada; reprovações corrigidas e re-testadas.
- [x] **9. Câmera orbital em 3ª pessoa** — `O`, mouse, roda, colisão e retorno ao ombro; testada com rifle e retorno ao ombro (troca de arma coberta pelas baterias de animação).

## Testes obrigatórios (executados)

- [x] `node tools/cdp_favela.mjs` em 1600×900: mapa FAVELA, sem exceções JS, sem 404.
- [x] Console: `failedRequests` vazio.
- [x] Soldado: idle, walk, run, fire, crouch, reload, jump, pistol, morte.
- [x] Faca: equipar, andar, correr, pular, golpear (sem clipes de faca).
- [x] Novos personagens: spawn, escala, rotação, arma na mão, animações.
- [x] Mapas: tris < 350k, draws < 120, GLB < 60 MB (Favela: 319.512 tris / 96 draws / 39,0 MB).
