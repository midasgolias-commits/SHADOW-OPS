# FAVELA — Bíblia visual (referências estudadas)

> Objetivo: reconstruir no Blender uma favela carioca com a mesma linguagem visual dos vídeos de referência,
> em escala de jogo (~200 × 200 m), casas **entráveis**, ruas, becos, escadarias, muretas, lajes e vegetação.
> Nada de “favela de desenho”: tijolo exposto, concreto manchado, tinta descascada, fios, caixas d'água e sujeira.

## 1. Vídeos analisados

| ID | Uso | Duração | O que foi observado |
|---|---|---|---|
| `-OSXjP0xSuA` | Referência principal (Squad/Favela) | ~? | Visão geral, becos, escadarias, laje, paleta, praça com fonte, valão, Cristo no horizonte |
| `VIoIqPz3yxA` | Referência de gameplay (Penha/Arma 3) | ~? | Casas 2–3 andares, tijolo, escadas externas, ruas estreitas, vielas |
| `gp4-IKq9uOg` | Referência de rua/ladeira | ~? | Rua de terra vermelha, muros de contenção, casas simples, vegetação densa |
| `SugDLy7Zwos` | **Guia do mapa** (mais importante) | 7:52 | Beco de escadaria com grafite, paredão de concreto, rocha exposta, rua principal com carros, casas azuis/verdes/rosas, fios, pneus, bananeiras |
| `DXD8jTH1q1U` | Gameplay (PUBG-like) | 15:57 | Terra vermelha, valas, água barrenta, bambu, mata, casebres de madeira (apoio para vegetação/valão) |

Frames extraídos em `refs-shadowops/sheets/` (`OSX`, `PENHA`, `GP4`, `SUG`, `DXD`).
Frames em alta resolução podem ser extraídos com `refs-shadowops/tools/make_sheets.py` ou `ffmpeg`.

## 2. Paleta (amostrada dos frames)

| Uso | Hex aproximados |
|---|---|
| Tijolo exposto | `#8E4A32`, `#A9553B`, `#7A3B2A`, `#B96A4A` |
| Argamassa / reboco claro | `#C9B8A6`, `#D8CBB8`, `#B7A48E` |
| Reboco pintado — verde-água | `#2F7F86`, `#3E8E8A`, `#4FA39A` |
| Reboco pintado — verde | `#5A8F4E`, `#2F6B4F`, `#7FA05A` |
| Reboco pintado — amarelo | `#D9A63C`, `#E3B34C`, `#C9952F` |
| Reboco pintado — rosa/pele | `#D8A7A0`, `#C98B84`, `#E0B48F` |
| Reboco pintado — azul | `#4A7FA5`, `#3E6F96`, `#6A9BB8` |
| Reboco pintado — branco sujo | `#E8E2D4`, `#D9D2C2` |
| Concreto | `#9A9890`, `#B0ACA2`, `#7E7C74`, `#6B6963` |
| Asfalto | `#4A4A48`, `#3E3E3C` |
| Terra vermelha | `#8B5A3C`, `#A66B45`, `#7A4A30` |
| Vegetação | `#4F7A3A`, `#6E9B45`, `#2F5E2E`, `#87A64B` |
| Céu quente | `#D8C9B8` (horizonte), `#9DB6C8` (alto), `#F2D2A8` (sol) |
| Sombra | `#5C6670`, `#6A7480` (fria, nunca preta) |

Regra: **70% terra/tijolo/concreto, 25% tinta pastel desbotada, 5% cor saturada** (portas, caixas d'água, roupas, grafite).
As cores são dessaturadas pelo sol e pela poeira; nada de RGB puro.

## 3. Arquitetura

### Volumes
- 2 a 4 andares; pé-direito 2,6–2,9 m; altura total 6–11 m.
- Largura de fachada 3–7 m; profundidade 6–10 m.
- Casas **encostadas** umas nas outras (0–0,3 m de vão), formando paredes contínuas.
- Recuos pequenos (0–1,5 m) só em esquinas e quintais.
- Lajes planas de concreto em ~85%; telhado de duas águas (telha cerâmica ou metálica) em ~15%.
- Platibanda de 0,5–0,9 m na laje; às vezes com plantas, caixa d'água e varal.
- Pilotis/loja aberta no térreo em algumas casas da rua principal.
- Escada externa de concreto em algumas casas (sobe pela lateral para o 2º andar).

### Fachadas
- Frente pintada; laterais e fundos frequentemente em **tijolo exposto**.
- Manchas de reboco caindo revelando tijolo (nunca textura uniforme).
- Concreto aparente em colunas, vigas e lajes (linhas horizontais a cada andar).
- Janelas pequenas (0,8–1,4 m), escuras, com grade de metal; algumas com caixilho de alumínio.
- Portas de metal/wood 0,9–1,1 × 2,1 m; muitas entreabertas.
- Ar-condicionado, medidor, canos aparentes, fios na fachada.
- Grafite/tag em muros e paredes de esquina; lambe-lambe.

### Becos e escadarias
- Largura 2–4 m (mínimo 1,5 m); piso de concreto ou terra.
- Escadarias de concreto com espelho 0,17–0,19 m e piso 0,25–0,30 m; largura 1,2–2,5 m.
- Muros de contenção de 1–3 m dos dois lados, com manchas de umidade e grafite.
- Corrimão de cano galvanizado em alguns trechos.
- Rocha exposta em um dos lados (morros do Rio).
- Vegetação saindo das frestas, mato nas beiradas.

### Coberturas e topo
- Caixa d'água cilíndrica (azul, preta ou branca) em 60% das casas; às vezes duas.
- Antena de TV, prato de satélite, varal com roupas.
- Telhado metálico ondulado com ferrugem; telha cerâmica vermelha em casas mais antigas.
- Muros de divisa entre lajes.

### Rua principal
- Asfalto ou concreto, 7–9 m, meio-fio pintado de verde, calçada estreita.
- Lojas no térreo: padaria, bar, mercadinho, oficina; toldos e placas simples.
- Carros velhos (Gol, Uno, Kombi), motos, bicicletas.
- Postes de concreto com transformador e emaranhado de fios.
- Pneus empilhados, caixas, botijões, lixo, entulho.
- Bananeiras, palmeiras, mangueiras nos quintais e calçadas.

### Vegetação
- Bananeira (folhas largas), palmeira imperial, mangueira (copa grande), bambu, arbustos.
- Mato alto em terrenos vazios, beira de valão e encostas.
- Trepadeiras em muros; vasos e plantas nas lajes.

### Água / valão
- Canal de concreto, água barrenta esverdeada, margens com mato e entulho.
- Ponte de concreto simples; canos de esgoto aparentes.

## 4. Layout do mapa (proposta)

Área jogável ~200 × 200 m; eixo norte = +Y no Blender (= −Z no jogo).
- **Rua Principal** no sul (y ≈ −85), asfalto, 9 m, lojas e carros.
- **Praça** a leste (x ≈ +55, y ≈ −60): fonte, palmeiras, banquinhos, campinho.
- **Beco Central** subindo do sul ao norte (x ≈ 0): escadaria larga, paredões, grafite, rocha.
- **Rua do Meio** a meia encosta (y ≈ −10), casas pastel, bar, mercearia.
- **Becos secundários** em zigue-zague (x ≈ −45, −20, +25, +50), escadas e patamares.
- **Valão** a oeste (x ≈ −90) com ponte e margem de mato.
- **Igrejinha/capela** no alto (x ≈ +20, y ≈ +55), torre simples, referência de silhueta.
- **Mirante** no ponto mais alto (y ≈ +80) com muro e vista.
- **Cristo Redentor** e morros como backdrop fora dos limites (não colidível).
- Spawns: ataque no sul (rua principal), defesa no alto (mirante/capela); pontos de captura A/B no beco central e na praça (conceito de domínio, sem bombas).

## 5. Iluminação e clima

- Sol baixo, quente (`#FFD9A0`), ângulo ~25–35°, sombras longas e definidas.
- Céu com bruma quente no horizonte; azul acinzentado no alto.
- Contraluz suave; sombras frias (`#5C6670`), nunca pretas.
- Poeira/umidade no ar: névoa sutil a partir de ~60 m.
- Contraste alto nas paredes iluminadas, becos em sombra profunda.
- Época: fim de tarde (golden hour), sem chuva.

## 6. O que evitar (reprovação automática)

- Casas limpas, cores saturadas, estilo cartoon/low-poly liso.
- Ruas largas demais, quarteirões regulares, aspecto de subúrbio americano.
- Tudo com a mesma altura/material; ausência de tijolo, manchas e fios.
- Texturas esticadas, sem escala; tijolo gigante ou minúsculo.
- Becos vazios, sem escada, sem muro, sem vegetação.
- Objetos flutuando, casas enterradas, telhados atravessando paredes.
- Portas sem vão real (casa não entrável) ou escada impossível de subir.
- Luz fria/meio-dia, céu limpo demais, sombras pretas.
- Repetição visível do mesmo módulo (mesma casa lado a lado).

## 7. Escala e referências de câmera

- Olho do jogador: 1,65 m; câmera TPS ~2,6 m atrás e 0,6 m acima.
- Porta 2,1 m; carro 1,5 m de altura; mureta 1,8–2,2 m; caixa d'água 1,0–1,5 m.
- Beco: 2,5 m de largura; escada sobe 3 m a cada 6–8 m de projeção.
- Rua principal: 9 m de asfalto + 1,5 m de calçada de cada lado.

## 8. Critérios de aceitação (resumo)

1. Silhueta e densidade: parece uma favela carioca vista de longe? (telhados irregulares, lajes, caixas d'água, fios)
2. Rua/beco: dá vontade de entrar? Escadas, muros, sombra, grafite, vegetação?
3. Materiais: tijolo, reboco descascado, concreto manchado, metal enferrujado — na escala certa?
4. Cores: paleta dessaturada com 5% de cor? Sem roxo/ciano neon?
5. Vida: carros, pneus, botijões, roupas, plantas, lixo — o suficiente para parecer habitado?
6. Jogabilidade: casas entráveis, escadas subíveis, ruas conectadas, sem becos sem saída desnecessários?
7. Performance: GLB < 60 MB, < 350k triângulos, draw calls < 120 no mapa.
8. Técnica: sem z-fighting, objetos flutuando, buracos, texturas esticadas.

> A nota final é dada pelo agente crítico (`favela-critic`). Só entregar com **todos** os itens acima aprovados.
