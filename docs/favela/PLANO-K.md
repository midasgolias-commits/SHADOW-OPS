# PLANO K — contingência pós-parecer J (06/12/2026)

> **Status:** plano parado, aguardando o crítico e o testador da revisão J.
> Nada aqui foi aplicado: `src/`, `assets/` e o GLB continuam os da J para não
> invalidar o teste ao vivo. Este documento só vira execução se o parecer J
> reprovar ou apontar P1/P2 de arte.

## Por que a K existe

Os cinco bloqueadores da I fecharam na J (build servido = snapshot, hitmarker,
decal, recuo e faca). Sobram os pontos de arte que já vinham da I e que a J5
**não** resolveu por completo. Eles aparecem nas 25 vistas e são os candidatos
naturais a derrubar a média abaixo de 8,5.

## Candidatos, com evidência e conserto

### 1. Nuvens-blob (`views_J/street_wide`, `mirante_cristo`)
- **O que se vê:** cúmulos pintados como bolhas circulares empilhadas, com
  contorno repetido e sombra chapada; no mirante elas formam um “cacho” no
  centro do céu.
- **Onde:** `tools/favela/make_sky.py:55` (`clouds()`), textura do céu.
- **Conserto K:** trocar as bolhas por 3 camadas de cúmulos achatados (base
  reta, topo assimétrico), com borda dissolvida e opacidade 0,55–0,8; reduzir a
  repetição e afastar o núcleo do enquadramento do mirante. Sem blur global.
- **Aceite:** em `street_wide` e `mirante_cristo` nenhuma nuvem tem contorno de
  círculo; o céu lê como encoberto frio com volume, não como adesivo.

### 2. Hera em discos (`views_J/plaza`, `street_bar`)
- **O que se vê:** a trepadeira do muro da praça é uma fileira de “moedas”
  verdes espaçadas, com o fundo do muro aparecendo entre elas.
- **Onde:** textura `ivy` em `tools/favela/make_foliage.py:141`; aplicação em
  `build_map.py:94/108` (`vines_x`/`vines_y`).
- **Conserto K:** folhas menores e mais numerosas, 3–4 tamanhos, sobreposição
  de 60–70%, talos visíveis, topo denso e cauda rala; reduzir o blur para 0,3.
  Aumentar a densidade UV por metro (`u = (x1-x0)/1.1`).
- **Aceite:** a hera cobre a parede como massa contínua; a 3 m não se vê o
  padrão de discos nem o reboco entre folhas.

### 3. Elipses verdes no asfalto (`views_J/street_wide`)
- **O que se vê:** poças circulares verde-água no meio da rua, com borda dura e
  reflexo chapado; parecem decalques, não água.
- **Onde:** `core.py:681` (`puddle()` usa `MATS["water"]`, cor 0.075/0.115/0.10
  e `seg=16`); chamadas em `build_map.py:231`.
- **Conserto K:** água neutra escura (0.055/0.060/0.065, rough .55), disco
  irregular de 12 lados com raio 0,35–0,7 m, e só nas bordas/guias; no meio da
  rua, substituir por mancha de umidade fina sem brilho.
- **Aceite:** nenhuma elipse verde legível a 10 m; o asfalto continua sujo, mas
  sem “bolhas”.

### 4. Montanha NW facetada (`views_J/aerial`)
- **O que se vê:** a serra noroeste é um bloco de faces triangulares grandes,
  com uma faixa cinza-escura lisa entre a vegetação; o topo termina em arestas
  retas.
- **Onde:** `build_map.py:2726–2735` (`P.mountain`), primitiva em
  `props.py:1012` (`mountain()`), textura `mountain*`.
- **Conserto K:** subir a subdivisão da malha (mais anéis/segmentos), variar a
  crista com ruído de 2 escalas, escurecer a face sul e cobrir a base com
  vegetação; textura com estratos, não gradiente liso.
- **Aceite:** no `aerial` não há triângulo maior que ~8 m visível; a silhueta
  da serra é irregular e a face cinza lê como rocha.

### 5. Fonte-pagode (`views_J/plaza`)
- **O que se vê:** três tigelas empilhadas com a mesma forma, parecendo um
  bolo/pagode; a água é um disco escuro e não há cascata entre níveis.
- **Onde:** `props.py:505` (`fountain()`), tigelas em `zb 1.18/1.82/2.40`.
- **Conserto K:** reduzir o diâmetro das tigelas de cima e afastá-las, dar
  inclinação ao aro, adicionar 3 quedas finas de água (`water_clear`) entre
  níveis e espuma no pé; manter a bacia e a coluna.
- **Aceite:** na vista da praça a fonte lê como água em 3 níveis, não como
  escultura de pedra; sem jatos verticais tipo poste.

### 6. Identidade “Polícia” do soldado (`chars_J/soldier_1_rosto`)
- **O que se vê:** camuflado + boné preto + óculos escuros; nada diz Polícia.
  O menu diz “Polícia”, o modelo não.
- **Onde:** avatar/skin do soldier; ver `src/core/Assets.js` e o preview.
- **Conserto K:** tarja/braçadeira “POLÍCIA” legível no braço esquerdo e nas
  costas do colete (textura simples, sem mexer no FBX fonte); manter o
  military como 2ª opção.
- **Aceite:** a 8 m dá para ler “POLÍCIA” nas costas; rosto e silhueta
  continuam os aprovados.

### 7. Jump rígido (`anim_J/soldier/6_jump`)
- **O que se vê:** no ar a y=0,6 m, as pernas continuam em passada de caminhada,
  sem dobra de joelho nem tronco; o salto não lê.
- **Onde:** `CharacterAnimator.js:94` usa `jump`/`jump_run`; clipe `Rifle Jump
  Idle` em `AnimTable.js:4`.
- **Conserto K:** manter o clipe, mas somar uma dobra procedural de joelho
  (até 25°) e inclinação de tronco nos primeiros 0,25 s de ar; no pouso,
  agachar 0,12 s. Sem trocar a locomoção.
- **Aceite:** 3 stills (subida, ápice, descida) mostram pernas dobradas e
  tronco inclinado; o pouso tem absorção.

### 8. Reload ambíguo (`anim_J/soldier/4_reload`)
- **O que se vê:** o still em t=1,53 s pega o boneco ereto, fuzil na altura do
  peito, sem mão no carregador; não prova recarga.
- **Onde:** overlay `reload` (`CharacterAnimator.js:74`), prova em
  `tools/cdp_anim_fix.mjs`/`cdp_anim.mjs`.
- **Conserto K:** capturar 3 fases (0,35 / 0,55 / 0,75 do clipe) e, se o clipe
  não tiver mão no carregador, ajustar o peso do overlay e a pose da mão
  esquerda. Não inventar clipe novo.
- **Aceite:** as 3 fases mostram mão no carregador e o fuzil inclinado; a
  munição troca no HUD no mesmo intervalo.

### 9. Faca: arco pouco legível (`anim_J/*/7_knife`)
- **O que se vê:** a faca está na mão, mas o still a 32% do arco pega o braço
  junto ao corpo; o golpe não “desenha” o arco.
- **Onde:** `src/player/KnifeSlash.js`, congelamento em `cdp_anim*`.
- **Conserto K:** congelar em 55–60% do arco, com o braço cruzando o peito e a
  lâmina para fora; câmera 3/4 a 2,6 m. Se preciso, aumentar o arco em 10°.
- **Aceite:** em `7_knife` das 5 skins a lâmina está fora da silhueta e o braço
  cruza o peito; `hit()` continua no-op e o dano preservado.

### 10. Mãos sem close (`chars_J/*_2_tronco`)
- **O que se vê:** nenhuma prova de punho/empunhadura; o crítico já pediu close.
- **Onde:** `tools/cdp_chars.mjs` (3 stills por skin).
- **Conserto K:** adicionar `4_maos` por skin (câmera a 0,9 m do punho direito
  com a arma equipada) e um crop 2×.
- **Aceite:** 5 stills de mãos, dedos na empunhadura, sem atravessar o cabo.

## Ordem de execução (se reprovar)

1. Arte barata primeiro: puddles (3), hera (2), nuvens (1) — só textura/UV,
   sem tocar em geometria de colisão.
2. Montanha (4) e fonte (5) — geometria; rebuild do GLB e audit.
3. Soldado “POLÍCIA” (6) — textura/decal, sem FBX novo.
4. Animações (7, 8, 9) — procedural + provas de 3 fases.
5. `chars` com close de mãos (10) e recaptura de toda a evidência.
6. `freeze_critique.py --rev K`, QA 36/0/0, GLB servido = snapshot.
7. Crítico + testador novos; média ≥ 8,5, nenhuma categoria < 8, zero
   bloqueadores.

## O que NÃO fazer

- Não tocar no snapshot `renders/favela/critique_J/` (congelado).
- Não usar `assets/pubg`, `arena` nem o FBX fonte do soldado.
- Não reconstruir o J5 em cima do build atual sem antes salvar os scripts da J;
  a K é uma cópia, não um overwrite cego.
- Não publicar sem build stamp novo, commit e push pela conta
  `midasgolias-commits` (a conta atual não tem permissão).
