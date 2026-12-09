# PLANO DE RECONSTRUÇÃO DO MAPA — FAVELA SHADOW-OPS

**Data:** 06/12/2026  
**Papel:** crítico de mapa (subagente)  
**Escopo:** layout — ruas, becos, escadarias, morros, praça, mirante, densidade. **Não** altera código, assets, `.blend`, GLB, renders, colisores ou spawns.  
**Referência principal:** `renders/favela/video_ref/sug_0001..0059.jpg` (guia do mapa, 471 s; 59 frames a cada 8 s).  
**Referências secundárias:** `osx_*` (Squad/Favela, chuva/combate), `dxd_*`, `gp4_*`.  
**Mapa atual:** `renders/favela/views_K/*.png` (25 vistas, 06/12/2026); `views_J` e `fotos_J_10` para contexto.  
**Regra de evidência:** só afirmo o que está visível nos frames ou no código. O que não aparece está marcado como **não confirmado**. Dimensões da referência são **estimadas** por perspectiva; as do mapa atual vêm do código.  
**Céu:** o bug de céu/nuvens é conhecido e **não** entra no julgamento. Nenhuma conclusão deste plano depende do céu.

> **Status:** plano. Nada foi aplicado. As coordenadas são uma proposta de planta, não uma descrição do que existe. O documento é para o dono do mapa decidir o que reconstruir; não é uma ordem de execução cega.

---

## 0. Veredito em 10 linhas

1. O mapa atual tem conteúdo e densidade, mas a **planta** ainda é a de um subúrbio arrumado: rua reta e larga, beco central simétrico, praça em faixa com quadra, mirante na borda da praça e morro em terraços contínuos.
2. A referência é uma **encosta cortada por uma rua estreita e curva**, com muros de contenção no lado alto, casas de 2–4 pavimentos coladas no lado baixo, escadarias de 1,5–2,2 m e uma praça-bolsão com fonte.
3. O maior erro não é falta de props: é **topografia**. O vídeo é vertical (sobe e desce); o nosso mapa é quase todo plano e horizontal.
4. O segundo erro é **escala de rua**: 8 m de asfalto + 2 m de calçada de cada lado, com recuos e grama, mata o canyon de `sug_0055/0056/0059`.
5. O terceiro é **o beco**: 3,2 m de corredor, lances alinhados, corrimão de madeira/metal, vasos e placas; a referência é tijolo, cano enferrujado, entulho, curvas e 1,5–2,2 m.
6. A praça atual é uma **faixa de 60×5 m** com quadra; a referência (`osx_0009`) é um **bolsão de ~25×20 m** fechado por prédios, com a fonte de 3 níveis como foco.
7. O “mirante” atual é um banco no canto leste da praça, a 9 m; a referência (`sug_0043`) é um **terraço no alto**, com parapeito, portão, vegetação e vista.
8. O Cristo atual está num **morro verde** com palmeiras e pedestal; a referência (`osx_0007`) é um **marco pequeno num morro denso de casas**.
9. Falta a **rede de rotas**: hoje há uma escadaria principal; a referência tem escadas, becos planos de paralelepípedo, ladeiras e lajes.
10. **Aderência de planta: ~4/10. Conteúdo/props: ~7/10. Conjunto: ~5,5/10.** A meta é 8,0–8,5 sem refazer o jogo: manter o loop (ataque embaixo, defesa em cima) e reconstruir a planta em 3 camadas (rua, escadaria/becos, praça/mirante).

---

## 1. Leitura dos vídeos

### 1.1 Corpus, método e limites

| Vídeo | Duração | Frames | Intervalo | Uso |
|---|---:|---:|---:|---|
| `SugDLy7Zwos.mp4` | 471,4 s | 59 (`sug_0001`–`sug_0059`) | 8 s | Referência principal |
| `-OSXjP0xSuA.mp4` | 259,4 s | 22 (`osx_0001`–`osx_0022`) | 12 s | Secundária: chuva, combate, laje, praça |
| `DXD8jTH1q1U.mp4` | 956,1 s | 11 (`dxd_0001`–`dxd_0011`) | 90 s | Apoio: terra/água/vegetação |
| `gp4-IKq9uOg.mp4` | 676,8 s | 8 (`gp4_0001`–`gp4_0008`) | 90 s | Apoio: ladeira/terra vermelha |

- **Método:** abri os frames de layout em 1280 px (não só a folha de contato), um a um; descartei menus, loading e tutorial (`sug_0009`–`sug_0030`, `sug_0016`/`0017`). Comparei com as vistas atuais de layout (`aerial`, `street_wide`, `street_bar`, `beco_up/mid/down`, `plaza`, `mirante`, `mirante_cristo`, `kiosk`, `externo1_porta`, `int_sala_rua1`). As demais vistas (interiores/char) foram usadas só para contexto.
- **Limite de resolução:** 1280 px e compressão JPEG escondem fios finos, pratos e pequenos detalhes. Onde não deu para ler, está **não confirmado**.
- **Limite de perspectiva:** as larguras da referência são estimadas por comparação com o corpo do jogador/arma e com carros; não são medições. As do mapa atual vêm de `build_map.py` e são exatas.
- **Coordenadas:** o brief usa a convenção do Blender (z = −y). Para evitar ambiguidade, **este documento usa a convenção do jogo**: `x` leste, `z` sul (o morro fica em `z` negativo), `y` altura. A conversão está no Apêndice C.

### 1.2 A macro-planta da referência

#### 1.2.1 A rua: um corte na encosta, não uma avenida

A referência não tem “rua principal reta”. Tem uma **rua de 6–7 m, com 0,8–1,5 m de calçada, que curva e sobe**, encaixada entre um talude/muro de contenção no lado alto e uma fileira de prédios de 2–4 pavimentos colada no lado baixo. As provas:

- `sug_0050`: rua desce em S; à esquerda, muro de pedra/tijolo com grade metálica e casas acima; à direita, prédio de 3 pavimentos com fachada de azulejo, portão de metal e toldo; no centro, poste com **dois transformadores** e um emaranhado de fios; carros vermelhos/brancos parados de qualquer jeito; uma bifurcação à esquerda.
- `sug_0054`: a mesma rua sobe; à esquerda, cerca de tela e muro de pedra; à direita, o prédio de azulejo com balcão; poste com transformadores; a serra verde no fim da rua.
- `sug_0055`: rua sobe para uma curva; à esquerda, parede amarela em primeiro plano; à direita, casa branca/rosada de 2 pavimentos, encardida; carros nos dois lados; faixa de paralelepípedo junto à calçada; postes brancos; serra verde/rochosa ao fundo.
- `sug_0057`: à esquerda, casa azul de 2 pavimentos com base de tijolo; à direita, prédio rosa encardido com toldo metálico e muro de pedra baixo; rua sobe; carro vermelho e prata; serra ao fundo.
- `sug_0056`: rua-canyon: à esquerda, casa amarela com lona azul e base de tijolo; à direita, casarão rosa/branco de 2 pavimentos; **um carro ocupa quase toda a largura**; poste no centro; a rua desce.
- `sug_0045`: canyon de 4 pavimentos; tijolo exposto, fachadas azul/amarela, duas antenas parabólicas grandes, transformadores, fios; nuvem de poeira; cerca de madeira em primeiro plano.
- `sug_0059`: trecho mais largo, com caminhão, sedan azul, hatch escuro, pilha de pneus, taioba gigante, casa verde/amarela com lona azul, prédio de concreto/pedra à direita e casario subindo o morro.
- `sug_0035`: estrada curva contornando um morro verde, com faixa vermelha de ciclovia/calçada, canaleta de concreto com água corrente, prédio verde de 3 pavimentos à direita e mata à esquerda.
- `sug_0048`: largo com cerca de madeira, guia pintada de amarelo, monte de areia, carro coberto, escada subindo entre casas, poste com transformadores e serra ao fundo.

**Leitura:** a rua é o **nível baixo** da favela. Ela não é o eixo visual principal do mapa inteiro; é a borda por onde se entra e por onde os carros passam. O que domina é a **encosta** acima dela.

#### 1.2.2 As escadas e vielas: uma rede, não um corredor

- `sug_0037`: escada de ~2 m entre parede de concreto escuro (esquerda) e pilar de pedra/reboco bege (direita); **cano galvanizado enferrujado** em dois níveis à direita e outro cano à esquerda; degraus de concreto escuro, gastos; patamar e curva no topo; prédio alto de tijolo ao fundo; árvore à esquerda.
- `sug_0038`: detalhe da mesma escada: pedra bege rugosa, concreto escuro, cano enferrujado, entulho no degrau, pessoa subindo.
- `sug_0039`: a escada vista de baixo: ~2,2 m, concreto escuro à esquerda, pedra bege à direita, canos enferrujados, patamar/curva no topo, prédio alto ao fundo.
- `sug_0040`: outra escada, ~1,5–1,8 m, entre parede de concreto escuro e parede de pedra bege; cano enferrujado no topo; grelha metálica; prédio alto atrás.
- `sug_0046`: escada entre muros de concreto, mato alto, cerca de tela à direita, prédio de tijolo acima, laje/toldo no topo, rocha à esquerda.
- `sug_0004`: viela plana entre paredes de **tijolo aparente full-height**, ~1,8–2 m; tábua de madeira sobre um vão à direita; viga de concreto atravessada; porta ao fundo para um pátio com caixas d'água azuis, telhado de zinco e tambor azul.
- `sug_0053`: viela plana de **paralelepípedo**, ~2 m; prédio verde-escuro com portas de enrolar fechadas à esquerda; **cerca ondulada de metal** à direita; casa de tijolo ao fundo; árvores e céu.
- `osx_0008`: viela ainda mais estreita, ~1,2–1,5 m, entre parede azul-escura e porta metálica enferrujada; cerca ondulada azul à esquerda; mato; piso molhado.
- `osx_0013`: laje com parapeito de tijolo e grade de tubo verde; piso de tijolo vermelho; casas de tijolo/verde coladas; superfícies molhadas.
- `osx_0016`: laje de tijolo com parapeito de tijolo; caixas d'água, pratos, cerca ondulada verde, barraco de estrutura metálica, lona azul, prédio verde.
- `osx_0019`: laje atrás de parapeito de tijolo; pilares de concreto com ferro de espera; telhado de telha vermelha abaixo; mural verde grande com personagem e bandeira do Brasil.

**Leitura:** a circulação vertical é uma **rede**: escadas de 1,5–2,2 m com curvas/patamares, cano enferrujado, tijolo/concreto, entulho e lona; vielas planas de paralelepípedo; pelo menos um aperto de 1,2–1,5 m; lajes como camada paralela, com parapeito de tijolo, tanques, pratos, zinco e mural. O mapa atual tem **uma** escada larga e alguns patamares; falta a viela plana e a camada de laje.

#### 1.2.3 A praça: um bolsão com fonte, não uma quadra

`osx_0009` mostra:

- Fonte de **3 níveis** com bacia larga (~5–6 m de diâmetro), faixa de azulejo azul, concreto encardido, borda baixa; água escura, sem jatos altos.
- Piso de lajes de concreto quadradas, com **faixa verde pintada** curva, ralo e poças; chuva.
- À esquerda, prédio de 2 pavimentos vinho, com janelas gradeadas; ao lado, um bloco de concreto arruinado com vegetação no topo.
- À direita, prédio verde de 2 pavimentos com loja, toldo, banco e palmeira.
- A praça é **fechada por prédios em pelo menos 2–3 lados**; a fonte é o ponto focal; **não há quadra, gols, cones ou bola**.

**Leitura:** praça-bolsão de ~25×20 m, encaixada entre prédios de 2–3 pavimentos, com a fonte de 3 níveis no centro. A nossa praça é uma faixa de 60×5 m com quadra e a fonte atrás; a relação figura/fundo está invertida.

#### 1.2.4 O mirante e o Cristo: topo e marco distante

- `sug_0043`: terraço com prédio alto à esquerda, muro de pedra escuro, **portão de metal**, palmeira, vegetação tropical densa e piso de lajes; o minimapa mostra uma encosta urbanizada à beira-mar, com estradas curvas e nomes de comunidades cariocas. O mirante é **uma borda com vista**, não um corredor.
- `sug_0036`: escada sobe entre muro de concreto e **face de rocha**; prédios altos atrás; casa de tijolo acima; folhas grandes em primeiro plano. Confirma a lógica “favela encostada na cidade alta”.
- `osx_0007`: o Cristo é **pequeno no quadro (~10–12% da altura)**, em pé no topo de um **morro redondo completamente coberto de casas**, visto de uma encosta de mato alto com uma árvore grande. O pedestal quase não aparece; o que marca é a silhueta branca contra o céu.
- `sug_0035`: estrada curva contornando um morro verde, com a cidade abaixo. A favela está **acima** da estrada, não numa planície.

**Leitura:** o mirante é o **topo da encosta**, com parapeito, portão, vegetação e vista sobre telhados/cidade; o Cristo é um **marco distante** num morro **densamente urbanizado**, não um monumento de praça num morro verde.

#### 1.2.5 Densidade, telhados e fios

- `sug_0006`: passagem de laje entre paredes de tijolo, sob um **toldo de zinco enferrujado**; abaixo, um pátio com varais, escada, caixas d'água azuis e telhados de zinco; ao fundo, um morro **coberto de casas coloridas de 2–3 pavimentos**, com tanques, antenas e fios, e uma **montanha de rocha** enorme.
- `sug_0059`: **4–6 fios por poste**, transformador, lona azul, caminhão, pilha de pneus, casas subindo o morro.
- `sug_0050`/`sug_0051`: dois transformadores grandes, emaranhado de fios, duas antenas parabólicas, casa verde de 2 pavimentos com ar-condicionado, fachada vermelha, fachada de azulejo.
- `sug_0045`: 3–4 pavimentos, duas parabólicas, transformadores, fios, tijolo exposto.
- `osx_0016`: laje com tanques, pratos, zinco e barraco.
- `osx_0013`: casas de tijolo/verde **coladas**, com grade de tubo verde e piso de tijolo.

**Leitura:** a densidade é de **casas coladas, 2–4 pavimentos, vãos de 0,3–2 m**, telhados cheios de tanques/pratos/varais/zinco e fios em todas as direções. O mapa atual tem casas **soltas**, com recuos e grama, poucos fios e telhados uniformes.

#### 1.2.6 Materiais e vegetação

- Tijolo aparente, reboco descascado, concreto sujo, pedra rugosa, zinco enferrujado, lona azul, portas de enrolar verdes, azulejo, paralelepípedo, calçada portuguesa (na orla, `sug_0033`, não na viela), umidade, musgo, ferrugem.
- Vegetação tropical densa: bananeira, taioba, manga, mato nas juntas e nos terrenos vazios, trepadeira nos muros; palmeiras são **acento**, não default.
- O mapa atual usa reboco pastel limpo, concreto uniforme, palmeiras em toda parte e faixas de grama; a ênfase está errada.

### 1.3 O que não está confirmado

| Item | Status | Por quê |
|---|---|---|
| Canal/valão | **Não confirmado** | `sug_*` e `osx_*` não mostram um canal com clareza. `dxd_0010` tem água barrenta, mas é outro mapa. Não usar como prova. |
| Mar/litoral jogável | **Não confirmado / fora de escopo** | `sug_0033` é a orla, outra área; o minimapa de `sug_0043` mostra mar, mas o nosso mapa é encosta urbana. Copiar a lógica, não a geografia. |
| Becos sem saída | **Não confirmado** | `sug_0053` é passagem; `sug_0004` é passagem para pátio. Podemos inventar 2 becos de serviço como design, mas não como prova. |
| Quadra na praça | **Não confirmado** | `osx_0009` não tem quadra. A quadra atual é invenção nossa; pode sair ou virar campinho em outro terraço. |
| Larguras exatas | **Estimado** | Perspectiva; usar faixas (rua 6–7 m; escada 1,5–2,2 m; viela 1,8–2,2 m). |
| Altura/distância do Cristo | **Estimado** | `osx_0007` dá ~10–12% da altura do quadro; não há medida. |
| Funicular/cabo aéreo | **Não visto** | Não adicionar. |
| Rede exata de ruas | **Não confirmado** | O minimapa é pequeno; não copiar literalmente. |

---

## 2. Mapa atual x referência

### 2.1 O que o mapa atual acerta (e deve ser mantido)

1. **Densidade e intenção:** ~326 casas visíveis, 15 detalhadas + ~311 de fundo; não é um quarteirão vazio.
2. **Beco com esforço:** ponte de madeira, ombreiras de rocha, portas, janelas, hera, vasos, tarp e grafite. A intenção de quebrar o eixo existe; o problema é a escala.
3. **Rua com conteúdo:** Uno, Kombi, Fusca, Chevette, CB750, bar, dumpsters, pneus, caixotes, botijões, barraca e pôsteres. Os modelos são bons; a distribuição é que é arrumada.
4. **Praça com programa:** fonte de 3 níveis, azulejo, bancos, barracas, quiosque, varais e vegetação. A fonte está certa; o entorno está errado.
5. **Paleta na família:** tijolo, concreto, teal, amarelo, rosa desbotado; o `externo1_porta` tem pintura descascada boa.
6. **Cristo existe e lê como estátua:** corpo, pedestal baixo, de frente para o mirante; a escala caiu. Falta o contexto (morro denso).
7. **Casas entráveis:** portas, janelas, ar-condicionado, medidores, interiores. A base é boa; o re-fit vem depois.
8. **Sistema técnico:** height grid, colisores, navmesh, QA 36 PASS, snapshot/GLB. Não jogar isso fora.

### 2.2 Tabela vista x frame x veredito

| Vista atual | Frames de referência | O que a referência mostra | O que a vista atual mostra | Veredito |
|---|---|---|---|---|
| `street_wide` | `sug_0059`, `sug_0055`, `sug_0057`, `sug_0050`, `sug_0054`, `sug_0056` | Rua 6–7 m, curva e declive/aclive, muro de contenção no lado alto, casas 2–4 pav. coladas, fios/transformadores, caminhão, pneus, lona, calçada estreita, serra ao fundo | 8 m reto e plano, 2 m de calçada, casas soltas com recuo/grama, 7 carros na mesma fila, 3–4 fios finos, bar limpo, palmeiras, sem caminhão/pneus no quadro | **Reprova** (planta errada; conteúdo parcial) |
| `street_bar` | `sug_0055`, `sug_0058`, `sug_0052` | Bar de esquina com toldo remendado, cadeiras de plástico gastas, tralha, parede encardida, janela de bar, fios | Fachada simétrica “BAR DO ZÉ”, paredes limpas, mesas alinhadas, calçada larga, sem tralha | **Parcial** (limpo/arrumado demais) |
| `beco_up` | `sug_0037`, `sug_0039`, `sug_0040` | Escada 1,5–2,2 m, cano galvanizado enferrujado, tijolo/concreto bruto, curva, entulho, prédio alto ao fundo | Escada 3,5–4,5 m visual, lances alinhados, corrimão de madeira/metal fino, paredes de tijolo limpas, vasos, luminárias laranja, placas | **Reprova** |
| `beco_mid` | `sug_0037`, `sug_0004`, `sug_0046` | Patamares curtos, tábua/ponte, canos, fios, entulho, umidade | Escada larga e simétrica, ponte de madeira com guarda-corpo preto, vasos, paredes limpas | **Parcial** (tem ponte/rocha; escala errada) |
| `beco_down` | `sug_0053`, `sug_0004`, `osx_0008` | Viela plana de paralelepípedo, cerca ondulada, portas de enrolar, 1,8–2,2 m, esgoto/umidade | Corredor de 5–6 m, piso liso, portas azuis/verdes, paredes de pedra, banco, sem fios | **Reprova** |
| `plaza` | `osx_0009` | Praça fechada por prédios 2–3 pav., fonte 3 níveis ~5–6 m, faixa verde/azulejo, piso de laje, chuva, sem quadra | Praça 60×5 m, fonte 3 níveis r=2,7, quadra/gols/cones/bola, muro de contenção contínuo, área aberta, “HORTIFRUTI” | **Reprova** |
| `mirante` | `sug_0043`, `sug_0036`, `osx_0007` | Terraço no alto, parapeito, portão, palmeira, vegetação, vista de cidade/mar, prédio alto ao lado | Banco no canto leste da praça (9 m), parapeito, vista de telhados e morro verde com Cristo | **Reprova** (não é mirante) |
| `mirante_cristo` | `osx_0007` | Cristo pequeno (~10–12%) sobre morro densamente urbanizado, mata, névoa | Cristo ~15% sobre morro verde com palmeiras, pedestal branco visível, casas esparsas | **Reprova** |
| `aerial` | `sug_0006`, `sug_0059`, `osx_0007` | Encosta urbanizada irregular, casas coladas 2–4 pav., lajes/tanques/pratos/zinco, rua curva, mata, Cristo ao longe | Grid de casas soltas, 7 terraços contínuos, ruas retas, palmeiras uniformes, pastel uniforme, Cristo em morro verde | **Reprova** |
| `kiosk` | `sug_0059`, `sug_0052` | Comércio de rua encostado, toldo, tralha, fios, parede encardida | Quiosque branco simétrico, menu legível, banquetas alinhadas, praça limpa | **Parcial** |
| `externo1_porta` | `sug_0002`, `sug_0004` | Fachada remendada, tijolo exposto, porta de metal, laje, fios, entulho | Parede rosa com pintura descascada (bom), porta azul, piso de paver regular, planta grande | **Aprova com ressalva** (material bom; entorno regular) |
| `int_sala_rua1` e demais interiores | `sug_0001`, `sug_0004` | Interiores pequenos, apertados, remendados, pouca luz | Salas grandes, teto alto, paredes brancas, TV/tapete, limpo | **Parcial** (fora do escopo de layout; re-fit P2) |

**Nota:** “Reprova” aqui é **reprova de planta/linguagem**, não de esforço. O mapa tem bons props; o que não fecha é a macro.

### 2.3 As oito quebras estruturais

1. **Rua reta, larga e plana.** O código atual: 8 m de asfalto (`STREET_Y0..Y1 = -20..-12`), 2 m de calçada de cada lado, eixo reto em x. A referência: 6–7 m, curva, declive/aclive, calçada de 0,8–1,5 m.
2. **Beco largo, simétrico e limpo.** O código atual: `BECO_W = 3.2`, `BECO_W_VIS = 2.4`, 6 lances de 8 degraus, offsets de ±0,30 m. A referência: 1,5–2,2 m, 8–10 lances curtos, offsets de ±1 m, curvas, cano enferrujado, entulho.
3. **Praça em faixa com quadra.** O código atual: `PLAZA_Y0..Y1 = 23..28` (5 m de profundidade), quadra de 11,6×7,8 m, dois gols, cones, bola. A referência: bolsão de ~25×20 m, fonte como foco, sem quadra.
4. **Mirante na borda da praça.** O código atual: parapeito em `X1=30`, banco em `x=27.8`, `y=9`. A referência: terraço no topo, com queda e vista.
5. **Morro em 7 terraços contínuos.** O código atual: 7 tiers de 5,9 m de profundidade, 3 m de altura, `x ±34`, duas escadarias retas em `x=±18`. A referência: encosta irregular, casas coladas, mata, curvas.
6. **Cristo em morro verde.** O código atual: `chx=181`, `chy=20`, `chz=14`, escala 0,34, numa crista verde com 48 casas esparsas. A referência: morro denso, estatua pequena, sem pedestal visível.
7. **Casario de caixas soltas.** O código atual: casas de 6–8 m de largura, recuos, grama, rotações 0°/90°, fundo em fileiras. A referência: casas de 3–5 m, coladas, 2–4 pav., lajes/tanques/pratos.
8. **Uma rota, sem laje.** O código atual: beco central + ruas planas; a ponte do beco não é acessível. A referência: escadas + vielas planas + ladeiras + lajes.

### 2.4 O que sobra (excesso)

| Item | Onde | Por que sobra |
|---|---|---|
| Quadra de futsal completa, dois gols, cones, bola | `plaza()` | A referência não tem quadra na praça; ela domina o enquadramento e empurra a fonte para segundo plano. |
| 7 terraços contínuos de 5,9 m | `morro()` | Lê como fortaleza/arquibancada; a referência é irregular. |
| Duas escadarias retas de 7 patamares em `x=±18` | `morro()` | Repetição e simetria; a referência tem escadas encaixadas entre casas. |
| Muro de contenção contínuo de 3 m na rua | `street_wall()` | A referência tem muros segmentados, com casas, portões, escadas e vegetação. |
| Calçadas de 2 m + faixa verde + grama | `ground()` | Subúrbio; a referência tem calçada estreita, terra, mato e carro encostado. |
| Cadeiras brancas de plástico alinhadas, mesas limpas | `street_bar`, `plaza` | A referência tem cadeiras gastas, tralha, mesa torta. |
| Placas comerciais limpas no beco (`SALÃO`, `TABACARIA`, `FARMÁCIA`, `PADARIA`, `CASA DO PÃO`) | `beco()` | A referência é residencial; no máximo 1–2 placas pequenas e velhas. |
| Corrimão de madeira + metal preto “design” | `wood_rail`/`metal_rail` | A referência é cano galvanizado enferrujado, fixado na parede. |
| Luminárias laranja em postes a cada poucos metros no beco | `beco()` | Iluminação de condomínio; a referência tem um ou outro ponto de luz, fios e sombra. |
| Vasos/planters simétricos nos patamares | `beco()` | A referência tem entulho, latas, tábua, lona; vaso é exceção. |
| Palmeiras em todos os patamares e na praça | `morro()`, `plaza()` | Palmeira é acento; a referência é manga/banana/mato. |
| “HORTIFRUTI”, menu de lanches legível, quiosque branco | `plaza()`, `kiosk` | Comércio de favela é remendado, com toldo, cartaz torto, tralha. |
| Tampas/remendos circulares perfeitos | `ground()` | A referência tem remendo irregular, sem círculo. |
| Casas soltas com recuo/grama no núcleo | `houses()`, `background_district()` | A referência é colada; recuo/grama é condomínio. |

### 2.5 O que falta

- Rua curva, com declive/aclive e muro de contenção segmentado no lado alto.
- Fileira sul de 2–4 pavimentos **colada** na calçada, com toldos, balcões, janelas, portas de enrolar, caixas de ar, fios e emendas.
- Escadaria estreita (1,5–2,2 m) com 8–10 lances curtos, curvas, patamares, cano enferrujado, tijolo/concreto, entulho, lona, fios.
- Viela plana de paralelepípedo, com cerca ondulada, portas de enrolar e 1,8–2,0 m.
- Ladeira/escadão de serviço, ligando a rua ao terraço superior.
- Praça-bolsão de ~30×14 m, fechada por prédios, com fonte de 3 níveis como foco, sem quadra.
- Mirante no topo, com parapeito de 1,05 m, queda de 12 m, vista sobre telhados e Cristo.
- Cristo pequeno num morro **denso de casas**, sem pedestal visível, sem palmeiras na crista.
- Lajes acessíveis (pelo menos 1 rota), com parapeito de tijolo, tanques, pratos, zinco, varais e mural.
- Fios em quantidade (4–6 por poste), transformadores, drops, pratos, tanques, zinco.
- Vegetação tropical (banana, taioba, manga, mato, trepadeira), não palmeiras.
- Sujeira/umidade: base de parede escura, musgo, poça, remendo, entulho, terra vermelha.
- Três rotas jogáveis (principal, viela, ladeira) e cobertura vertical.

---

## 3. Planta proposta

### 3.0 Convenção de coordenadas

- **Jogo:** `x` = oeste→leste (−100..+100); `z` = norte→sul (−70..+85; o morro fica em `z` negativo, a rua/ataque em `z` positivo); `y` = altura.
- **Blender:** `x_blender = x_jogo`; `y_blender = -z_jogo`; `z_blender = y_jogo`.
- O brief fala “rua em z=−15,5” e “praça em z~18–25”: são coordenadas Blender. No jogo, a rua está em **z=+12..+20** e a praça em **z=−28..−23**. O Cristo do brief (“x~110”) é a **face urbanizada da serra**; a estátua está em **x=181**, na crista de trás. Este plano corrige a leitura e propõe a estátua em **x=150**.
- Todos os números abaixo são **proposta**; o que existe hoje está na coluna “atual”.

### 3.1 Princípios de desenho

1. **O morro é o personagem.** A rua é um corte na base; a escadaria é a espinha; a praça é uma prateleira; o mirante é a borda de cima; o Cristo é o marco distante.
2. **Verticalidade antes de largura.** O jogador deve subir/descer 20 m entre a rua e o mirante; a leitura de favela vem da sobreposição de níveis, lajes e escadas.
3. **Rua-canyon, não avenida.** 7 m de asfalto + 1,2 m de calçada; prédios colados; muro de contenção no lado alto; carros/props encostados; fios.
4. **Três rotas.** Principal (escadaria), flanco (viela estreita), serviço (ladeira). Todas chegam à praça e ao mirante; nenhuma é um corredor único.
5. **Praça como bolsão.** 30×14 m, fechada em 3–4 lados, fonte no centro, 4 entradas, sem quadra.
6. **Mirante como borda.** 18×12 m no topo, parapeito de 1,05 m, queda de 12 m, 3 acessos, vista.
7. **Cristo como marco.** Pequeno (~10%), sobre um cone denso de casas, com névoa; sem pedestal branco, sem palmeiras na crista.
8. **Densidade colada.** Casas de 3–5 m, 2–4 pav., paredes-meias, vãos de 0,3–2 m; lajes com tanques/pratos/zinco.
9. **Sujeira estrutural.** Tijolo aparente, reboco caindo, base úmida, entulho, lona, ferrugem, terra vermelha; não “vaso e hera”.
10. **Não copiar a geografia.** A referência é uma favela carioca à beira-mar; o nosso mapa é encosta urbana. Copiar a lógica, não o mar.

### 3.2 Setores e polígonos

> Coordenadas em metros do jogo. `y piso` é o piso andável; `y topo` é a altura máxima construída/terreno. A rua é plana no P0; o grade é P1 (ver 3.4).

| ID | Setor | x0 | x1 | z0 | z1 | y piso | y topo | Função | Ação |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| S1 | Rua principal (asfalto) | −60 | +90 | curva 13..20 | curva 13..20 | 0 | 0 | Circulação, site A, combate | Rebuild (curva + 7 m) |
| S2 | Calçadas | −60 | +90 | ±1,2 da rua | ±1,2 da rua | 0,14 | 0,14 | Circulação | Rebuild (1,2 m) |
| S3 | Fileira sul | −40 | +70 | 21,2 | 33,2 | 0 | 13 | Fachadas 2–4 pav., bar, lojas, spawn coberto | Rebuild (colada) |
| S4 | Muro de contenção norte | −60 | +90 | 10,8 | 11,8 | 0 | 1,2–3,5 | Contenção, cobertura, casas acima | Rebuild (segmentado) |
| S5 | Beco/escadaria | −1,3 | +1,3 | −20 | +13 | 0 | 9 | Rota 1, acesso a B | Rebuild (9 lances) |
| S6 | Viela/aleia | +7,0 | +8,8 | −20 | +14 | 0 | 9 | Rota 2, flanco | New |
| S7 | Ladeira oeste | −34 | −26 | −16 | +17 | 0 | 9 | Rota 3, serviço | New |
| S8 | Praça | −14 | +16 | −34 | −20 | 9 | 9 | Site B, fonte, convivência | Rebuild (30×14) |
| S9 | Mirante | +16 | +34 | −62 | −50 | 21 | 21 | Vista, power position | New (mover) |
| S10 | Morro W | −40 | −10 | −60 | −34 | 9 | 21 | Casas, escada | Rebuild (4 tiers) |
| S11 | Gully 1 | −10 | −4 | −62 | −34 | 9 | 21 | Drenagem/mata | New |
| S12 | Morro C | −4 | +16 | −62 | −34 | 9 | 21 | Casas, escadão principal | Rebuild (5 tiers) |
| S13 | Gully 2 | +16 | +22 | −60 | −34 | 9 | 21 | Drenagem/mata | New |
| S14 | Morro E | +22 | +40 | −60 | −34 | 9 | 21 | Casas, ladeira leste | Rebuild (4 tiers) |
| S15 | Morro do Cristo | +105 | +195 | −45 | +45 | 0 | 34 | Backdrop, Cristo | Rebuild (cone) |
| S16 | Fundo sul | −90 | +90 | +33,2 | +70 | 0 | 10 | Casario/background | Rebuild (quarteirões) |
| S17 | Largo oeste | −60 | −40 | +22 | +38 | 0 | 0 | Spawn/entrada, barraca | New |
| S18 | Largo leste | +70 | +90 | +22 | +38 | 0 | 0 | Spawn/entrada, caminhão | New |
| S19 | Distrito leste | +40 | +100 | −20 | +40 | 0 | 15 | Transição/Cristo road | Rebuild |
| S20 | Distrito oeste | −90 | −60 | −30 | +30 | 0 | 15 | Transição/encosta | Rebuild |

**Eixo da rua (centro do asfalto):**

| x | z centro | y (P0 plano) | y (P1 grade) |
|---:|---:|---:|---:|
| −60 | 24,0 | 0 | 0 |
| −45 | 21,0 | 0 | 0,4 |
| −30 | 18,5 | 0 | 0,8 |
| −15 | 17,0 | 0 | 1,1 |
| 0 | 16,5 | 0 | 1,4 |
| +15 | 16,0 | 0 | 1,7 |
| +30 | 16,0 | 0 | 2,0 |
| +45 | 17,0 | 0 | 2,3 |
| +60 | 19,0 | 0 | 2,6 |
| +75 | 22,0 | 0 | 2,8 |
| +90 | 26,0 | 0 | 3,0 |

- **Asfalto:** 7,0 m (z centro ±3,5). **Calçadas:** 1,2 m (z centro ±3,5 a ±4,7). **Total:** 9,4 m.
- **Beco:** boca em `x=0, z=13` (borda norte do asfalto), largura 2,6 m visível / 2,0 m livre; sobe 9 m até `z=−20`.
- **Fileira sul:** frente em `z = z_centro + 4,7`; 12 m de profundidade; 2–4 pavimentos (6–13 m); blocos de 8–14 m com juntas de 0,3–1,0 m e 3 vielas de 3 m (x=−20, +20, +50) ligando o spawn à rua.
- **Muro norte:** segue `z = z_centro − 4,7`, altura 1,2–3,5 m, segmentos de 4–8 m, com 5 aberturas: beco (x=−1,3..+1,3), viela (x=+7..+8,8), ladeira oeste (x=−34..−26), escada oeste (x=−18..−16), escada leste (x=+34..+36).

### 3.3 Croqui em texto

```
PLANTA — x horizontal (−100..+100), z vertical (−70 topo/norte .. +85 base/sul)
Norte = topo; Sul = base; o morro sobe para cima; o Cristo fica à direita.

x:        -100   -80   -60   -40   -20    0   +20   +40   +60   +80  +100
z=-70     ##################################################################
z=-62     ####  [mata/crista y=23]        [MIRANTE 18x12, y=21]      ####
z=-56     ####  [Spur W]  [G1]  [Spur C]  [G2]  [Spur E]  [Cristo cone]
z=-50     ####  [Spur W]  [G1]  [Spur C]  [G2]  [Spur E]  [x=105..195]
z=-42     ####  [Spur W]  [G1]  [Spur C]  [G2]  [Spur E]  [y=0..34]
z=-34     ####  [Spur W]  [muro norte + escada p/ mirante]  [Spur E]  ####
z=-27     ####  [ladeira O]  [PRAÇA 30x14 — fonte (1,-27)]  [kiosk]  ####
z=-20     ####  [beco x=0]      [viela x=8]                    ####
z=+13     ##########  RUA — S-curve, 7 m, y=0  #####################
z=+17     ##########  [site A]  ####################################
z=+21     ##########  [fileira sul 2-4 pav.: bar, lojas, toldos]  ####
z=+33     ##########  [fundo da fileira]  ##########################
z=+38     ##########  [spawn ataque x=-30..+30, y=0]  ##############
z=+70     ##########  [quarteirões de fundo]  ######################

Legenda: #### = fora do núcleo jogável/backdrop; [ ] = setor; G1/G2 = gullies.
```

**Leitura do croqui:** a rua é uma faixa curva no terço inferior; o beco sobe ao centro; a viela sobe ao lado leste; a ladeira sobe a oeste; a praça é uma bolsa entre o beco e o muro norte; o mirante é uma laje no topo, entre dois espigões; o Cristo é um cone à direita, fora do núcleo.

### 3.4 Perfil longitudinal (corte norte-sul em x=0)

```
y=23  ........................................  crista/mata
y=21  ................  MIRANTE  ................  parapeito 1,05
y=12,5 ..............  terraço dos defensores  ....
y=9   ..............  PRAÇA / fonte  ................
y=6   ........  beco, lance 5  ........
y=3   ....  beco, lance 2  ....
y=0   RUA ........................  fileira sul 2-4 pav.
z:   +38   +21  +13   +4   -6   -20   -34   -42   -50   -62
```

- **P0:** rua plana em y=0; beco 0→9; praça 9; terraço dos defensores 12,5; mirante 21; crista 23.
- **P1:** rua com grade 0→3 m de oeste para leste; o beco começa em y=1,4 no x=0; a praça sobe para 9; o mirante 21. O grade é opcional; se o height grid não aguentar, manter a rua plana e compensar com muros/calçadas escalonadas.

### 3.5 Rotas e tempos

| Rota | Waypoints (x, z, y) | Extensão | Tempo alvo | Largura | Uso |
|---|---|---|---:|---:|---|
| **R1 principal** | (0, 37, 0) → (0, 20, 0) → (0, 13, 0) → (0, −20, 9) → (8, −34, 9) → (10, −50, 21) → (24, −56, 21) | ~95 m | 30–38 s | 2,0–2,6 m | Ataque principal; defesa de B |
| **R2 viela** | (8, 37, 0) → (8, 20, 0) → (8, 14, 0) → (8, −20, 9) → (12, −34, 9) → (10, −50, 21) → (24, −56, 21) | ~85 m | 25–32 s | 1,8–2,0 m | Flanco; rat run; mais escura |
| **R3 ladeira O** | (−28, 37, 0) → (−28, 17, 0) → (−34, 8, 3) → (−34, −8, 6) → (−14, −24, 9) → (8, −34, 9) → (10, −50, 21) → (24, −56, 21) | ~110 m | 35–45 s | 3,2–4,0 m | Serviço/flanco; mais exposta |
| **R4 ladeira L** | (80, 37, 0) → (70, 20, 0) → (60, 10, 3) → (52, 0, 6) → (48, −12, 9) → (42, −24, 12) → (38, −36, 15) → (34, −48, 18) → (34, −52, 21) | ~120 m | 40–50 s | 3,4 m | Flanco longo; veículo/moto |
| **R5 telhados (P2)** | (8, −16, 9) → escada (9, −16, 12) → laje (12, −24, 12) → escada (14, −34, 15) → escadão (10, −50, 21) → mirante | ~45 m | 15–20 s | 1,2–2,0 m | Atalho exposto; 1 rota acessível |

- **Regra:** nenhuma rota pode ser >50% mais longa que a mais curta; cada uma precisa de 3–4 coberturas por 20 m; a viela é o aperto, a ladeira é a exposição, a principal é a direta.
- **Tempo de rotação dos defensores:** terraço (z=−37, y=12,5) → praça (z=−27, 10 m) → mirante (z=−56, 25 m) → ladeira leste (z=−44..−30) → rua (z=20): 15–25 s entre B e o mirante.

### 3.6 Spawns, sites e zonas

| Ponto | Time | x | z | y | yaw | Nota |
|---|---|---|---:|---:|---:|---:|---|
| ATT-1..5 | Polícia | −30, −15, 0, +15, +30 | 37,5 | 0 | norte | Atrás da fileira sul; 2 saídas (largos O/L) + 3 vielas |
| ATT-W | Polícia | −50 | 34 | 0 | leste | Largo oeste; alternativa |
| ATT-E | Polícia | +80 | 34 | 0 | oeste | Largo leste; alternativa |
| DEF-1..5 | Bandido | −10, −5, 0, +5, +10 | −36..−38 | 12,5 | sul | Terraço atrás da praça; 2 saídas (escada de serviço e espigão W) |
| DEF-M | Bandido | +24 | −56 | 21 | sul | Mirante; alternativa |
| Site A | — | +2 | +17 | 0,14 | — | Rua/largo, 5×4 m; 3 entradas; coberto pelo muro/barraca |
| Site B | — | +1 | −27 | 9,0 | — | Praça/fonte, 6×6 m (fonte no meio); 4 entradas |
| Site C (opcional) | — | +24 | −56 | 21 | — | Mirante, 4×3 m; só se o modo tiver 3 sites |

- **Zona de ataque:** x=−30..+30, z=33..40 (atrás da fileira sul).
- **Zona de defesa:** x=−14..+16, z=−38..−20 (praça + terraço).
- **Segurança de spawn:** nenhum spawn pode ter linha de visão para o spawn inimigo; a fileira sul (12 m de profundidade, 6–13 m de altura) bloqueia o ataque; o muro norte (3,5 m) + terraço bloqueiam a defesa. Cada spawn tem 2 m de raio livre e 2 saídas.
- **Mudanças em relação ao atual:** site A sai de `(1, 27)` para `(2, 17)`; site B sai de `(−4, −18)` para `(1, −27)`; defensores saem de `z=−21..−17, y=8,94` para `z=−36..−38, y=12,5`; atacantes ficam em `z=37,5` (antes 34).

### 3.7 Colisão, altura e navmesh

- **Height grid:** manter o sistema atual (`navCell=0,75`, `CollisionWorld` com height grid). A rua é plana no P0; o beco, a viela, a ladeira e o escadão do mirante ganham funções de altura por trecho.
- **Funções de altura (proposta):**
  - `becoHeight(z)`: z=13→−20; 9 lances de 5–6 degraus (rise 0,1875, run 0,30); patamares de 1,8–2,8 m; offsets de ±1,0–1,4 m; y=0→9.
  - `vielaHeight(z)`: z=14→−20; 6 trechos de rampa (10–14%) + 4 degraus; y=0→9.
  - `ladeiraOHeight(z)`: z=17→−16; 3 trechos de rampa (12–15%) + 2 patamares; y=0→9.
  - `ladeiraLHeight(x,z)`: ao longo dos waypoints; 4 trechos de rampa (16–19%) + 3 trechos de degraus; y=0→21.
  - `miranteStairHeight(z)`: z=−34→−50; 4 lances de 10 degraus + 3 patamares; y=9→21.
  - `streetHeight(x)` (P1): linear 0→3 m; se não, 0.
- **Colisores:** frentes das casas, muros, parapeitos, bacia da fonte, barracas, quiosque, carros, caminhão, pilhas de pneus, caixotes, bancos, paredes laterais das escadas, guard-rail da ladeira. A ponte do beco fica a 3 m (vão livre ≥2,6 m).
- **Passagens livres:** beco 2,0 m; viela 1,8 m; ladeira 3,2 m; escadão do mirante 2,0 m; nenhum degrau >0,20 m sem rampa; nenhum vão >0,30 m no piso.
- **Navmesh:** testar as 5 rotas com bots; nenhuma rota pode ficar presa; a viela de 1,8 m tem a principal e a ladeira como alternativas; o mirante tem 3 entradas; a praça tem 4; os sites são alcançáveis em 30–40 s.
- **Interiores:** 8–12 casas entráveis no núcleo, 2 saídas cada (frente/fundos ou frente/janela), 8–20 m², teto 2,4–2,7 m, sem linha de visão longa. Os 12 interiores atuais podem ser re-fit; não são P0.
- **Lajes:** 2–3 lajes acessíveis (P2), parapeito de 1,0 m, tanque/prato/zinco, 1 escada da viela; a rota é exposta e não pode virar acampamento (2 saídas).

### 3.8 Câmeras de comparação

> Coordenadas do jogo; `lens` em mm; alvo em `(x, y, z)`. As câmeras atuais de `render_views()` não cobrem a referência; estas cobrem.

| Nome | Loc | Alvo | Lens | Para comparar com |
|---|---|---|---:|---|
| `cmp_59_street` | (−8, 3,2, 22,5) | (+30, 2,0, 12,0) | 28 | `sug_0059` (canyon, muro, caminhão, pneus) |
| `cmp_55_street_up` | (−38, 2,8, 25,0) | (−10, 3,5, 17,0) | 28 | `sug_0055`/`0057` (subida, casa branca/rosa, carros) |
| `cmp_37_beco` | (0, 2,6, 12,8) | (0, 8,5, −6,0) | 30 | `sug_0037`/`0039` (largura, cano, curva) |
| `cmp_40_beco_top` | (0, 9,8, −18,0) | (0, 13,5, −30,0) | 30 | `sug_0040` (últimos lances, muro, praça) |
| `cmp_53_alley` | (+8, 1,8, 12,0) | (+8, 4,5, −10,0) | 26 | `sug_0053` (viela plana, cerca ondulada) |
| `cmp_09_plaza` | (−9, 10,6, −22,0) | (+1, 10,0, −28,0) | 30 | `osx_0009` (fonte, enclosure) |
| `cmp_43_mirante` | (+24, 22,2, −56,0) | (+6, 16,0, −20,0) | 28 | `sug_0043` (parapeito, vista) |
| `cmp_07_cristo` | (+24, 22,2, −56,0) | (+150, 30,0, 0,0) | 35 | `osx_0007` (ratio, morro denso) |
| `cmp_16_laje` | (+10, 12,5, −24,0) | (+18, 12,0, −32,0) | 24 | `osx_0016` (laje, tanque, prato) |
| `cmp_48_largo` | (−45, 2,2, 32,0) | (−25, 3,0, 18,0) | 28 | `sug_0048` (largo, escada, monte) |
| `cmp_aerial` | (+80, 80, 90) | (0, 10, −10) | 35 | `sug_0006`/`0059` (macro) |

### 3.9 O que muda no código/dados (não agora)

> Isto é um mapa de implementação, não uma alteração. Nada abaixo foi executado.

| Arquivo | O que muda | Risco |
|---|---|---|
| `tools/favela/build_map.py` | Constantes de rua/beco/praça; `ground()` (curva, 7 m, calçada 1,2 m); `street_wall()` (segmentos); `terraces()` (praça 30×14, mirante); `beco()` (9 lances, offsets, cano, remover placas/vasos/luminárias); `plaza()` (sem quadra, fonte r=3, enclosure); `morro()` (3 espigões/2 gullies, 4–5 tiers); `backdrop()` (cone do Cristo); `background_district()` (quarteirões colados); `render_views()` (câmeras de comparação) | Alto (estrutural) |
| `tools/favela/props.py` | `background_house` (3–5 m, colada, 2–4 pav., laje/zinco); `pole`/`wire` (4–6 fios, transformador, drops); `fountain` (3 níveis, r=3); `christ` (escala/posição); `mountain_side` (saddle + cone); `barraca`/`tire_stack`/`dish`/`water_tank` | Médio |
| `tools/favela/housegen.py` | Larguras 3–5 m, paredes-meias, 2–4 pav., laje com parapeito, tijolo/reboco descascado, interiores 8–20 m² | Médio |
| `tools/favela/export_game.py` | `ATT`/`DEF`/`SITES`/`ZONES`/`BOUNDS`; `favelaFloorAt` para beco/viela/ladeira/escadão; validação de folga 2 m; regenerar `FavelaData.js` | Alto (nav) |
| `src/world/FavelaData.js` | **Gerado**; não editar à mão. Novos spawns/sites/boxes/floorAt | Alto |
| `src/core/Game.js` | `camera.far`, fog, luzes (se o novo horizonte mudar); nada de layout | Baixo |
| QA (`freeze_critique.py`, `audit`, `render_views`) | 25 vistas + 10 câmeras de comparação; `mirante_cristo` na lista; 36 PASS; GLB servido = snapshot | Médio |

**Disciplina de snapshot:** o incidente da revisão I (GLB servido ≠ snapshot) não pode repetir. Depois do rebuild: gerar o GLB, copiar para `assets/maps/favela.glb`, conferir SHA-256, congelar o snapshot, rodar QA, e só então renderizar as vistas. Nada de “olhar o .blend e achar que o jogo está igual”.

### 3.10 Riscos e mitigação

| Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|
| Refatorar o height grid/`favelaFloorAt` quebra a navegação | Alta | Alto | Manter a função atual do beco; adicionar funções separadas para viela/ladeira/escadão; testar cada rota com bot antes de fechar |
| Aumentar casas/fios estoura tris/draws | Média | Alto | LOD/impostor no fundo; remover 7 terraços/quadra; fundir estáticos; meta ≤350k tris/≤110 draws |
| Rota única dominante (beco) | Média | Médio | Tempos 25–45 s; viela mais curta, ladeira mais longa; cobertura e chokes diferentes |
| Spawn/site novo bloqueado | Média | Alto | Validar 2 m de raio e 1,8 m de altura no export; testar 5v5 |
| Interiores desalinhados com as casas novas | Média | Médio | Re-fit depois do blockout; portas/janelas voltadas para as ruas novas |
| Escopo de arte grande demais | Alta | Alto | P0 primeiro; não reconstruir tudo de uma vez; side-by-sides por vista |
| Licença de asset externo | Média | Médio | Só CC0/CC-BY verificado; créditos; nada de “Download Free” sem licença |

---

## 4. O que manter, mover e demolir

### 4.1 Manter

| ID | Elemento | Por quê | Observação |
|---|---|---|---|
| K-01 | Loop ataque embaixo → defesa em cima | É a espinha do modo Favela; não precisa mudar | Manter sites A/B; C opcional |
| K-02 | Beco no eixo x=0 | É a âncora visual e a rota mais direta | Rebuild, não mover |
| K-03 | Fonte/praça como marco | A referência tem fonte; a nossa já tem 3 níveis | Recentrar e ampliar |
| K-04 | Cristo como marco distante | A referência tem; a nossa já tem | Mover para o cone e urbanizar |
| K-05 | Carros/moto/bar/quiosque | Modelos bons, linguagem certa | Re-distribuir/envelhecer |
| K-06 | Interiores entráveis | Diferencial do mapa | Re-fit, não refazer do zero |
| K-07 | Height grid/colisores/navmesh | Base técnica estável | Atualizar, não substituir |
| K-08 | Pintura descascada, grafite, tarp, entulho | Já estão na linguagem | Aumentar, não inventar do zero |
| K-09 | Densidade (~326 casas) | O mapa não é vazio | Re-tipologia: colada, 2–4 pav. |
| K-10 | QA/snapshot/GLB | Cultura do projeto | Manter 36 PASS e SHA |

### 4.2 Mover

| ID | Elemento | De (atual) | Para (proposto) | Por quê |
|---|---|---|---|---|
| M-01 | Praça | x=−30..+30, z=−23..−28 (60×5 m) | x=−14..+16, z=−34..−20 (30×14 m) | Deixar de ser faixa; virar bolsão |
| M-02 | Mirante | x=27,8, z=−24, y=9 | x=+16..+34, z=−62..−50, y=21 | Precisa de topo, queda e vista |
| M-03 | Quadra/gols | Praça | Terraço inferior (x=−24..−12, z=−14..−6, y=5) ou remover | A referência não tem quadra na praça |
| M-04 | Spawn dos defensores | x=−12..+4, z=−21..−17, y=8,94 | x=−10..+10, z=−36..−38, y=12,5 | Sair da praça; defender o terraço |
| M-05 | Site A | (1, 27, 0,14) | (2, 17, 0,14) | Site na rua, não atrás dela |
| M-06 | Site B | (−4, −18, 9,01) | (1, −27, 9,0) | Site no centro da praça |
| M-07 | Bar | Fileira sul, centro | Esquina x=−14..−8, z=21,2 | Bar de esquina, com toldo e tralha |
| M-08 | Quiosque | Muro norte da praça | Canto SE x=+14, z=−21 | Liberar a parede norte; criar canto |
| M-09 | Cristo | x=181, z=−20, y=15,75 | x=150, z=0, y=34 (cone) | Marco distante em morro denso |
| M-10 | Rua | Reta z=16, 8 m+2 m | S-curve, 7 m+1,2 m | Canyon/curva |
| M-11 | Palmeiras | Morro/praça em massa | 2–3 acentos (praça/mirante) | Palmeira é acento, não default |
| M-12 | “HORTIFRUTI”/menu | Praça/quiosque | Largo leste ou removido | Comércio de rua, não vitrine |

### 4.3 Demolir (substituir no rebuild)

| ID | Elemento | Onde | Por quê |
|---|---|---|---|
| D-01 | 7 terraços contínuos | `morro()` | Fortaleza; virar 3 espigões/2 gullies |
| D-02 | Duas escadarias retas em x=±18 | `morro()` | Simetria; virar escadas encaixadas |
| D-03 | Muro contínuo de 3 m na rua | `street_wall()` | Virar segmentos com casas/portões/escadas |
| D-04 | Quadra, dois gols, cones, bola | `plaza()` | Não é a referência; sair ou ir para terraço |
| D-05 | Faixa verde/grama e calçada de 2 m | `ground()` | Subúrbio; virar calçada estreita/terra/mato |
| D-06 | Cadeiras brancas/mesas alinhadas | `street_bar`/`plaza` | Limpo demais; envelhecer/desalinhar |
| D-07 | Placas comerciais no beco (80%) | `beco()` | Residencial; 1–2 placas velhas no máximo |
| D-08 | Corrimão de madeira/metal preto | `beco()` | Virar cano galvanizado enferrujado |
| D-09 | Luminárias laranja em série | `beco()` | Iluminação de condomínio; poucos pontos |
| D-10 | Vasos/planters simétricos | `beco()` | Virar entulho/lata/tábua |
| D-11 | Banco do “mirante” na praça | `plaza()` | Não é mirante; mover para o topo |
| D-12 | Morro verde + pedestal + palmeiras do Cristo | `backdrop()` | Virar cone denso, sem pedestal |
| D-13 | Fileiras de casas soltas no núcleo | `background_district()` | Virar quarteirões colados |
| D-14 | Tampas/remendos circulares perfeitos | `ground()` | Remendo irregular |
| D-15 | 4 torres altas | Já removidas na J | Não reintroduzir |

### 4.4 Resumo por área

- **Rua:** manter o asfalto/props; demolir a largura/retidão/grama; mover o bar para a esquina; reconstruir a fileira sul colada e o muro norte segmentado.
- **Beco:** manter a posição/eixo, a ponte, a rocha, o tarp e o grafite; demolir a largura, a simetria, as placas, os vasos e as luminárias; reconstruir 9 lances, cano, tijolo, entulho.
- **Praça:** manter a fonte e os bancos; demolir a quadra e a faixa; mover o quiosque; reconstruir o bolsão e o muro norte.
- **Mirante:** mover para o topo; demolir o banco na praça; construir parapeito/queda/3 acessos.
- **Morro:** demolir os 7 terraços e as 2 escadarias; reconstruir 3 espigões/2 gullies, 4–5 tiers, casas coladas, mata.
- **Cristo:** mover para x=150; demolir o morro verde/pedestal/palmeiras; construir cone denso.
- **Fundo:** demolir as fileiras soltas; reconstruir quarteirões colados, 2–4 pav., lajes/tanques/zinco.
- **Interiores:** manter; re-fit depois.

---

## 5. Assets

### 5.1 Princípios e licenças

1. **Arquitetura primeiro procedural.** As casas, lajes, escadas, muros e fios devem continuar no `housegen`/`props`/`build_map`, porque precisam de escala, colisão e estilo coerentes. Asset externo de casa favela raramente encaixa em escala/colisão e vira “kit” visual.
2. **Texturas e props externos.** O maior ganho externo é **textura PBR** (tijolo, reboco, concreto, zinco, asfalto, terra, telha, madeira, ferrugem) e **props** (tanque, prato, ar-condicionado, pneu, botijão, caixote, barraca, moto, carro, caminhão).
3. **Licença verificada.** CC0 = uso livre; CC-BY = crédito obrigatório; **evitar CC-BY-NC/ND**; “Download Free” no Sketchfab **não** significa CC0. Verificar a página de cada asset e guardar o texto da licença.
4. **Escala/estilo.** Assets realistas de alta poligonagem não entram no fundo; usar low-poly/LOD para o fundo e procedural para o núcleo.
5. **Créditos.** Atualizar `CREDITOS.md` e `docs/favela/CREDITOS-MODELOS.md` com autor, URL, licença e modificações.

### 5.2 Fontes CC0/CC-BY

| Fonte | Licença típica | O que buscar | Cuidado |
|---|---|---|---|
| **Poly Haven** (`polyhaven.com`) | CC0 | Texturas: `Corrugated Iron`, `Corrugated Iron 02/03/04/05`, `Worn Corrugated Iron`, `Rusty Corrugated Iron`, brick, concrete, plaster, asphalt, dirt, roof tiles, wood; HDRIs de céu (P2) | Textura é tileable; conferir escala (1–3 m) |
| **ambientCG** (`ambientcg.com`) | CC0 | Brick, Concrete, Plaster, Asphalt, Ground, Roofing, Wood, Metal, Rust | Baixar 1K/2K; conferir normal/roughness |
| **ShareTextures** (`sharetextures.com`) | CC0 (verificar item) | Tijolo, concreto, reboco, telha, madeira, zinco | Verificar licença por pack |
| **Texture Ninja** (`texture.ninja`) | CC0 | Fotos de textura (parede, chão, metal) | Resolução variada; tratar como base |
| **Quaternius** (`quaternius.com`) | CC0 | `Ultimate Buildings Pack`, `Downtown City MegaKit`, `Ultimate Modular Ruins`, Nature/Vehicles | Low-poly; usar no fundo/LOD, não no núcleo |
| **Kenney** (`kenney.nl`) | CC0 | `City Kit (Commercial/Suburban/Industrial/Roads)`, furniture/props | Estilo limpo; usar como blockout/fundo |
| **Poly Pizza** (`poly.pizza`) | Varia (CC0/CC-BY) | Props: tanque, prato, ar-condicionado, pneu, botijão, caixote, barraca, moto | Filtrar CC0/CC-BY; verificar cada modelo |
| **Sketchfab** (`sketchfab.com`) | Varia (CC0/CC-BY/CC-BY-NC) | “favela house”, “Brazilian favela”, “laje”, “water tank”, “satellite dish”, “AC unit”, “tire”, “moto”, “VW Kombi”, “Fiat Uno”, “barraca”, “botijão” | **“Download Free” ≠ CC0**; abrir a licença; evitar NC/ND |
| **OpenGameArt** (`opengameart.org`) | Varia (CC0/CC-BY/GPL) | Texturas, decals, vegetação, props | Verificar licença por item; GPL pode contaminar |
| **Freesound** | CC0/CC-BY | Áudio de favela (P2) | Fora do escopo visual; crédito |

### 5.3 Lista por elemento

| Elemento | Usar | Fonte/tipo | Licença | Para quê |
|---|---|---|---|---|
| Tijolo aparente, reboco caindo, concreto sujo | Textura PBR | Poly Haven/ambientCG/ShareTextures | CC0 | Paredes do beco, muros, casas |
| Zinco ondulado enferrujado | Textura PBR | Poly Haven (`Corrugated Iron`, `Worn`, `Rusty`) | CC0 (verificado) | Telhados, cercas, toldos |
| Asfalto/paralelepípedo/terra vermelha | Textura PBR | Poly Haven/ambientCG | CC0 | Rua, viela, largos, taludes |
| Telha/tijolo de piso | Textura PBR | Poly Haven/ambientCG | CC0 | Lajes, pátios, praça |
| Madeira/tábua | Textura PBR | Poly Haven/ambientCG | CC0 | Pontes, tapumes, caixotes |
| Ferrugem/metal | Textura PBR | Poly Haven/ambientCG | CC0 | Portões, canos, caixas |
| Casas favela (fundo/LOD) | Modelo low-poly | Quaternius Ultimate Buildings/Kenney City Kit | CC0 | Fundo, silhueta, LOD |
| Casas favela (núcleo) | **Procedural** | `housegen` + texturas | — | Escala/colisão/estilo |
| Lajes/parapeitos | **Procedural** | `housegen`/`build_map` + texturas | — | Telhados jogáveis, cobertura |
| Escadas | **Procedural** | `housegen.stair` + texturas | — | Rotas, colisão |
| Muros de contenção | **Procedural** | `build_map` + texturas | — | Segmentos, contenção |
| Fios/transformadores | **Procedural** | `props.pole/wire` | — | Spaghetti, drops |
| Vegetação (banana/taioba/manga/mato) | Modelo/procedural | Quaternius Nature/Kenney Nature; ou `props` | CC0 | Encosta, quintais, gullies |
| Carros/motos | Manter atuais; fundo low-poly | Modelos atuais; Quaternius/Kenney | CC0 (novos) | Rua, largos |
| Caminhão/carro coberto | Modelo/procedural | Quaternius/Kenney; ou caixa + tarp | CC0 | Rua/largo |
| Barracas/toldos | **Procedural** + props | `barraca` + Kenney/Quaternius | CC0 | Praça, rua, mirante |
| Tanques/pratos/AC/botijão/pneus/caixotes | Props | Poly Pizza/Sketchfab (verificar) ou procedural | CC0/CC-BY | Topo, beco, rua |
| Grafite/mural | Textura/decal | Original ou CC0 (ambientCG/OpenGameArt) | CC0 | Muros, lajes |
| Céu (P2) | HDRI | Poly Haven | CC0 | Substituir o bug, se for o caso |

**Candidatos do Sketchfab (não aprovados):** a busca retorna “Favela House” (SnowziN2, ~1,1k tris), “Pack of old houses” (iagoArt3D, ~2,2k tris), “Casa de Favela” (Fell_TW, ~8,6k tris), “Funky Favela” (Alistair_UON, ~188k tris), “Favela Building Low Poly” (Pbr_Studio, pago). **Nenhum tem licença visível na busca**; “Download Free” pode ser CC-BY ou CC-BY-NC. Só usar depois de abrir a página e confirmar CC0/CC-BY; o “Funky Favela” é pesado demais para o fundo.

### 5.4 O que não usar

- Asset pago/royalty-free com restrição (Poliigon, Textures.com) sem licença clara para o projeto.
- Modelo “Download Free” do Sketchfab sem verificar a licença; CC-BY-NC/ND.
- Asset ripado de jogo (GTA, PUBG, Call of Duty) ou textura de marca.
- Mural/logo/personagem copyrighted (ex.: o mural do Brasil em `osx_0019` é da referência; não copiar).
- Modelo realista de alta poligonagem (>50k tris) para fundo; quebra o orçamento.
- Pessoa/NPC realista; o mapa não tem NPCs e o estilo é low-poly.
- Textura de outra favela sem ajuste de escala/cor (ex.: `mosaic_wave` é calçada, não parede).

### 5.5 Créditos

- Manter `CREDITOS.md` e `docs/favela/CREDITOS-MODELOS.md` atualizados.
- Para cada asset: nome, autor, URL, licença (com link), data, modificações.
- CC-BY: crédito no jogo/menu/README; CC0: crédito opcional, mas registrar.
- Se um asset for substituído, remover o crédito antigo e o arquivo.

---

## 6. Aceite visual e jogável

### 6.1 Aceite por vista

| Vista | Precisa ver | Não pode ver | Frame de controle |
|---|---|---|---|
| `street_wide` | Rua 6–7 m, S-curve, muro de contenção segmentado no lado alto, fileira de 2–4 pav. colada no lado baixo, toldos/portas de enrolar, 4–6 fios/poste, transformador, caminhão, pilha de pneus, barraca, calçada estreita, terra/mato na guia | 8 m reto, 2 m de calçada, grama, casas soltas com recuo, carros todos na mesma fila, bar limpo, palmeiras, quadro vazio | `sug_0059`, `sug_0055`, `sug_0057`, `sug_0050` |
| `street_bar` | Esquina, toldo remendado, cadeiras de plástico gastas, tralha, parede encardida, janela de bar, fios | Fachada simétrica, paredes limpas, mesas alinhadas, calçada larga | `sug_0055`, `sug_0058` |
| `beco_up` | 2,0–2,6 m, 8–10 lances, curva/patamar, tijolo/concreto bruto, cano galvanizado enferrujado, entulho, lona, fios, uma luz | 3,5–4,5 m, lances alinhados, corrimão de madeira/metal preto, vasos, placas, luminárias laranja em série | `sug_0037`, `sug_0039`, `sug_0040` |
| `beco_mid` | Patamar, ponte/tábua, rocha, canos, fios, entulho, umidade | Escada larga/simétrica, guarda-corpo preto “design”, vasos | `sug_0037`, `sug_0004`, `sug_0046` |
| `beco_down` | Viela plana de paralelepípedo, cerca ondulada, portas de enrolar, 1,8–2,2 m, esgoto/umidade | Corredor de 5–6 m, piso liso, banco, paredes de pedra limpas | `sug_0053`, `sug_0004`, `osx_0008` |
| `plaza` | Bolsão 30×14, fonte 3 níveis r=3 como foco, prédios 2–3 pav. em 3 lados, faixa verde/azulejo, piso de laje, bancos, barracas, quiosque, fios | Quadra, dois gols, cones, bola, faixa de 60×5, muro contínuo, área aberta, “HORTIFRUTI” limpo | `osx_0009` |
| `mirante` | Terraço no topo (y=21), parapeito 1,05 m, queda de 12 m, telhados abaixo, Cristo à direita, banco/barraca/árvore, 3 acessos | Banco na borda da praça, campo verde plano, pedestal, palmeiras | `sug_0043`, `osx_0007` |
| `mirante_cristo` | Cristo ≤10–12% da altura, morro denso/escuro, névoa, casas/telhados abaixo | Cristo 15%+, morro verde, pedestal branco, palmeiras na crista | `osx_0007` |
| `aerial` | Rua S, 3 espigões/2 gullies, praça-bolsão, mirante, cone do Cristo, casas coladas 2–4 pav., lajes/tanques/pratos/zinco, 60% terra/tijolo/concreto | 7 terraços contínuos, ruas retas, grid de caixas soltas, palmeiras uniformes, pastel uniforme, morro verde | `sug_0006`, `sug_0059`, `osx_0007` |
| `laje` | Parapeito de tijolo, tanque, prato, zinco, varais, mural, rebar, 1 rota acessível | Telhado liso vazio, sem acesso, parapeito baixo demais | `osx_0013`, `osx_0016`, `osx_0019` |
| `interior` | 8–20 m², teto 2,4–2,7 m, 2 saídas, tijolo/concreto, mobília gasta | Sala grande, teto alto, paredes brancas, limpo | `sug_0001`, `sug_0004` |

### 6.2 Aceite de jogabilidade

| Critério | Meta | Como testar |
|---|---|---|
| Rotas | 3 rotas jogáveis (R1/R2/R3) + R4/R5 opcionais; nenhuma >50% mais longa | Bot/player cronometrado do spawn ao site B e ao mirante |
| Tempos | R1 30–38 s; R2 25–32 s; R3 35–45 s; R4 40–50 s | 10 corridas por rota; mediana |
| Spawns | Sem LOS entre spawns; 2 m de raio; 2 saídas; 1,8 m de altura | `export_game.py` + inspeção visual |
| Sites | A na rua, B na praça, C opcional no mirante; 3+ entradas cada | Teste de captura com 5v5 |
| Cobertura | 3–4 coberturas duras/20 m de rua; 2/patamar; 4/praça; 2/mirante | Mapa de cobertura + playtest |
| Colisão | Beco 2,0 m livre; viela 1,8 m; ladeira 3,2 m; degrau ≤0,20 m; vão ≤0,30 m | Raycast/colisão; caminhar cada rota |
| Navmesh | Bots sobem/descem todas as rotas; sem stuck | 5v5 bots, 10 runs; log de stuck |
| Interiores | 8–12 entráveis; 2 saídas; sem dead-end sem janela | Inspeção + bot |
| Lajes | 1 rota acessível; parapeito 1,0 m; 2 saídas | Playtest |
| Acampamento | Nenhum site com 1 entrada; nenhum ponto com LOS total | 10 runs; revisar kills/camp |
| Performance | ≤350k tris; ≤110 draws; 60 FPS alvo | Stats do GLB + profiler |

### 6.3 Aceite técnico

- **GLB/snapshot:** o `assets/maps/favela.glb` servido deve ser **byte a byte** o do snapshot; SHA-256 conferido; sem repetir o incidente da I.
- **QA:** 36 PASS / 0 WARN / 0 FAIL; 25 vistas 1600×900; 10 câmeras de comparação; `mirante_cristo` na lista.
- **Dados:** `FavelaData.js` gerado por `export_game.py`; sem edição à mão; `favelaFloorAt` cobre rua/beco/viela/ladeira/escadão/praça/mirante; bounds x ±100, z −70..+85.
- **Colisores:** sem furos no piso; sem flutuação; sem degrau >0,20 m; sem parede atravessável; ponte com vão ≥2,6 m.
- **Interiores:** portas/janelas alinhadas; sem casa “flutuando”; sem interior sem saída.
- **Assets:** licenças verificadas; créditos atualizados; sem asset ripado.
- **Regressão:** as vistas de interiores/char continuam válidas; o modo Favela não quebra; os bots não ficam presos.

### 6.4 O teste do crítico

O crítico deve conseguir reconhecer **a favela do vídeo** em cada vista, sem legenda:

1. **Rua:** um canyon estreito, curvo, com muro de contenção de um lado e casas coladas do outro, fios, caminhão, pneus e barraca.
2. **Beco:** uma escada de favela, 2 m, tijolo, cano enferrujado, entulho, curva, prédio alto ao fundo.
3. **Praça:** um bolsão fechado, fonte de 3 níveis, piso de laje, prédios 2–3 pav., sem quadra.
4. **Mirante:** um terraço no alto, parapeito, telhados abaixo, Cristo pequeno ao longe.
5. **Aéreo:** uma encosta urbanizada irregular, casas coladas, lajes/tanques/pratos/zinco, rua curva, mata, Cristo num cone denso.
6. **Laje:** parapeito de tijolo, tanque, prato, zinco, mural, vista.

Se o crítico disser “parece um condomínio com Cristo”, a planta falhou, mesmo que os props estejam bons.

### 6.5 Plano de teste

- **Blockout:** 1 dia; caixas cinzas nas coordenadas da planta; câmeras de comparação; medir rotas/tempos.
- **P0:** reconstruir rua/beco/praça/mirante/Cristo/fios; render 25 vistas + 10 comparações; side-by-sides.
- **P1:** viela/ladeiras, morro, fundo, grade, lajes, vegetação, interiores; 5v5 bots; 10 runs; log de rotas/tempos/stuck.
- **P2:** polimento, dead ends, drenagem, campinho, céu, performance; QA final 36 PASS.
- **Evidência:** guardar side-by-sides em `renders/favela/comparacao_<data>/`; SHA do GLB; prints das 6 vistas-chave; relatório de playtest.

---

## 7. Prioridades P0/P1/P2

### 7.1 P0 — bloqueadores de leitura (próximo ciclo)

| ID | Item | Impacto | Esforço | Depende | Aceite |
|---|---|---:|---|---|---|
| P0-01 | Rua S-curve + 7 m + calçada 1,2 m + fileira sul colada + muro norte segmentado | 5 | L | — | `street_wide`/`aerial` leem canyon/curva; sem grama/recuo/cadeiras brancas; 4–6 fios |
| P0-02 | Beco 2,0–2,6 m, 9 lances, curvas, cano enferrujado, tijolo/entulho; remover placas/vasos/luminárias | 5 | L | — | `beco_up/mid/down`; 2,0 m livre; 9 lances; sem placa acima de 2 m |
| P0-03 | Praça 30×14, fechada, fonte r=3, sem quadra, 4 entradas | 5 | M–L | P0-01/02 | `plaza`; fonte como foco; sem gols/cones |
| P0-04 | Mirante no topo (18×12, y=21, parapeito 1,05, queda 12 m, 3 acessos) | 5 | L | P0-03 | `mirante`; telhados abaixo; Cristo à direita |
| P0-05 | Cristo em cone denso (x=150), sem pedestal/palmeiras; serra rebaixada no setor | 4 | M–L | — | `mirante_cristo`; ≤10–12%; morro escuro/denso |
| P0-06 | Fios/topografia: 4–6/poste, transformador, drops, pratos, tanques, zinco | 4 | M | P0-01 | `street_wide`/`plaza`/`aerial`; topo cheio |

**Se só um item:** P0-01 (rua) — muda a primeira vista e o aéreo. **Se dois:** P0-01 + P0-02 (rua + beco). **Se três:** + P0-03 (praça). O mirante/Cristo são o “cartão-postal”; sem eles, o mapa ainda não fecha.

### 7.2 P1 — alto impacto

| ID | Item | Impacto | Esforço | Depende |
|---|---|---:|---|---|
| P1-01 | Viela (R2) + ladeira O (R3) + ladeira L (R4); 3 rotas | 5 | L | P0-01/02/03 |
| P1-02 | Morro 3 espigões/2 gullies, 4–5 tiers, muros segmentados, mata | 5 | L | P0-04 |
| P1-03 | Fundo em quarteirões colados (2–4 pav., 3–5 m, vãos 0,3–2 m) | 4 | L | P0-01 |
| P1-04 | Grade da rua (0→3 m) + calçada portuguesa em trecho + largos O/L + caminhão/carro coberto/pneus/barracas | 4 | M | P0-01 |
| P1-05 | Lajes acessíveis (1 rota) + lajes visuais com tanque/prato/zinco/varais | 4 | M–L | P0-03/04 |
| P1-06 | Vegetação: remover palmeiras, adicionar banana/taioba/manga/mato/trepadeira | 4 | M | P1-02 |
| P1-07 | Interiores re-fit (8–12, 2 saídas, 8–20 m²) | 3 | M | P1-03 |
| P1-08 | Muros segmentados, umidade, musgo, entulho, terra vermelha | 3 | M | P0-01/02 |

### 7.3 P2 — polimento

| ID | Item | Impacto | Esforço |
|---|---|---:|---|
| P2-01 | 2 becos sem saída de serviço (invenção de design, não prova) | 3 | S |
| P2-02 | Canaleta de drenagem no pé do muro/gullies (não valão) | 2 | S |
| P2-03 | Campinho no terraço inferior (se o design exigir) | 2 | S |
| P2-04 | Envelhecer placas/cartazes, reduzir legibilidade | 2 | S |
| P2-05 | Poças/umidade/remendos irregulares, sem elipse verde | 3 | S |
| P2-06 | Céu/nuvens (bug conhecido; fora do layout) | 3 | M |
| P2-07 | Performance/LOD/impostores; meta ≤350k tris/≤110 draws | 4 | M |
| P2-08 | QA final: 25 vistas + 10 comparações + 5v5 + SHA | 4 | M |

### 7.4 Sequência sugerida

1. **Semana 1 — blockout + P0:** congelar snapshot; câmeras de comparação; rua/beco/praça/mirante/Cristo/fios; rebuild; QA; side-by-sides. Sem tocar em interiores/char.
2. **Semana 2 — P1:** viela/ladeiras; morro; fundo; grade; lajes; vegetação; interiores; 5v5; corrigir rotas.
3. **Semana 3 — P2 + fechamento:** dead ends; drenagem; campinho; polimento; performance; QA final; GLB/snapshot; relatório.

### 7.5 Se só houver uma rodada

- **Ordem:** P0-01 → P0-02 → P0-03 → P0-04 → P0-06 → P0-05.
- **Corte:** não faça viela/ladeira/lajes/interiores agora; faça a rua, o beco, a praça e o mirante. O Cristo pode ficar para a segunda rodada se o orçamento apertar, mas o `mirante_cristo` continua reprovando.
- **Não faça:** alargar a rua, adicionar mar, transformar chuva em clima permanente, encher de NPCs, cobrir tudo de grafite, trocar todas as lajes por zinco, estreitar o beco abaixo de 2,0 m jogáveis, adicionar valão sem confirmação, aumentar o Cristo, usar a calçada portuguesa na praça inteira.

### 7.6 O que não fazer

1. Não alargar a rua; o problema é a limpeza/escala, não a falta de espaço.
2. Não copiar o litoral; `sug_0033` é a orla, outra área.
3. Não transformar chuva em clima permanente; `osx` é referência de material molhado.
4. Não encher de NPCs; a vida vem de objetos, marcas e luz.
5. Não cobrir tudo de grafite; tags esparsas + 1 mural.
6. Não trocar todas as lajes por zinco; 70–80% laje, 20–30% zinco no fundo.
7. Não estreitar o beco abaixo de 2,0 m jogáveis; a leitura de aperto vem de curvas/projeções/viela.
8. Não adicionar valão sem confirmação; no máximo canaleta de drenagem.
9. Não aumentar o Cristo; o problema é distância/contexto.
10. Não usar textura de outra favela sem ajuste; `mosaic_wave` é calçada, não parede.

---

## Apêndice A — Frames usados como evidência

| Frame | t≈ | O que provei | Uso |
|---|---:|---|---|
| `sug_0002` | 8 s | Fachada amarela remendada, tijolo exposto, laje com rebar, lona azul, fios, caixa de ar | Materiais/topo |
| `sug_0004` | 24 s | Viela de tijolo full-height, tábua, viga, pátio com caixas d'água, zinco | Viela/pátio |
| `sug_0006` | 40 s | Passagem de laje sob zinco, pátio, casas coloridas no morro, tanques, rocha | Densidade/laje |
| `sug_0032` | 248 s | Largo de asfalto, muro baixo, cerca, árvores, caminhão-tanque | Largo/entrada |
| `sug_0033` | 256 s | Calçada portuguesa em ondas, orla, cerca azul, caminhão-tanque | Calçada (orla, não viela) |
| `sug_0035` | 272 s | Estrada curva, ciclovia vermelha, canaleta com água, prédio verde, mata | Curva/drenagem |
| `sug_0036` | 280 s | Escada entre concreto e rocha, prédios altos, casa de tijolo | Escada/encosta |
| `sug_0037` | 288 s | Escada 2 m, cano enferrujado, pedra bege, concreto escuro, curva, prédio alto | Beco principal |
| `sug_0038` | 296 s | Detalhe da escada: pedra, cano, entulho, degrau gasto | Beco material |
| `sug_0039` | 304 s | Escada de baixo, 2,2 m, canos, patamar, prédio alto | Beco escala |
| `sug_0040` | 312 s | Escada 1,5–1,8 m, concreto/pedra, cano, grelha, prédio alto | Beco aperto |
| `sug_0043` | 336 s | Mirante, muro de pedra, portão, palmeira, vegetação, prédio alto, minimapa | Mirante |
| `sug_0044` | 344 s | Rua com muro amarelo/tijolo, prédio de pedra, árvores, rocha | Rua/muro |
| `sug_0045` | 352 s | Canyon 4 pav., tijolo, azul/amarelo, parabólicas, transformadores, poeira | Densidade/fios |
| `sug_0046` | 360 s | Escada entre concreto, mato, cerca de tela, tijolo, laje/toldo, rocha | Escada/vegetação |
| `sug_0048` | 376 s | Largo com cerca de madeira, guia amarela, areia, carro coberto, escada, poste | Largo/entrada |
| `sug_0049` | 384 s | Rua de cidade alta, prédios, loja “SALE”, muro de pedra | Contexto urbano (não favela) |
| `sug_0050` | 392 s | Rua em S, muro de contenção, grade, azulejo, 2 transformadores, carros, bifurcação | Rua/curva |
| `sug_0051` | 400 s | Close de poste/transformadores/fios, casa verde, parabólicas, azulejo | Fios/topo |
| `sug_0052` | 408 s | Esquina com laje/toldo vermelho, coluna de pedra, calçada estreita, poste | Rua/esquina |
| `sug_0053` | 416 s | Viela plana de paralelepípedo, portas de enrolar verdes, cerca ondulada, tijolo | Viela plana |
| `sug_0054` | 424 s | Rua sobe, cerca de tela, muro de pedra, azulejo, transformadores, serra | Rua/subida |
| `sug_0055` | 432 s | Rua sobe, parede amarela, casa branca/rosa, carros, paralelepípedo, serra | Rua/carros |
| `sug_0056` | 440 s | Rua-canyon, casa amarela/lona, casarão rosa, carro ocupa a largura, poste | Rua/aperto |
| `sug_0057` | 448 s | Rua sobe, casa azul/tijolo, prédio rosa/toldo, carros, serra | Rua/subida |
| `sug_0058` | 456 s | Pilha de pneus, taioba, parede azul, lona, casa amarela, caminhão, palmeira | Rua/props |
| `sug_0059` | 464 s | Fios, transformador, lona, caminhão, pneus, casas no morro, nuvens | Rua/fios/silhueta |
| `osx_0007` | 72 s | Cristo pequeno em morro denso de casas, mato, árvore | Cristo/morro |
| `osx_0008` | 84 s | Viela 1,2–1,5 m, parede azul, porta enferrujada, cerca ondulada, mato, molhado | Aperto/material |
| `osx_0009` | 96 s | Praça fechada, fonte 3 níveis, azulejo, faixa verde, prédios, chuva | Praça/fonte |
| `osx_0013` | 144 s | Laje, parapeito de tijolo, grade verde, piso de tijolo, casas coladas, molhado | Laje |
| `osx_0016` | 180 s | Laje de tijolo, parapeito, tanques, pratos, zinco, barraco, lona | Laje/topo |
| `osx_0019` | 216 s | Laje, parapeito, pilares com rebar, telha, mural verde/Brasil | Laje/mural |

**Não usei como prova:** `sug_0009`–`0030` (menus/loading/tutorial), `sug_0016`/`0017` (menu), `dxd_0010` (outro mapa; só material de água barrenta), `gp4_*` (apoio de terra/ladeira, não layout).

## Apêndice B — Vistas atuais inspecionadas

| Vista | O que olhei | Status |
|---|---|---|
| `aerial` | Rua reta, 7 terraços, grid de casas, palmeiras, Cristo verde | Reprova macro |
| `street_wide` | Largura, recuo/grama, carros, fios, bar | Reprova planta; conteúdo parcial |
| `street_bar` | Fachada simétrica, limpeza, mesas | Parcial |
| `beco_up` | Largura, lances, corrimão, vasos, placas, luzes | Reprova |
| `beco_mid` | Ponte, rocha, simetria, vasos | Parcial |
| `beco_down` | Largura, piso, portas, banco | Reprova |
| `plaza` | Faixa, fonte, quadra, muro, quiosque | Reprova |
| `mirante` | Banco na borda, parapeito, morro verde | Reprova |
| `mirante_cristo` | Cristo/pedestal/morro verde | Reprova |
| `kiosk` | Quiosque limpo/simétrico | Parcial |
| `externo1_porta` | Pintura descascada, porta, paver | Aprova com ressalva |
| `int_sala_rua1` | Interior grande/limpo | Parcial (fora do layout) |

**Não inspecionei uma a uma:** as 12 vistas restantes de interiores/char; usei `fotos_J_10` e `views_J` como contexto. O parecer de layout não depende delas.

## Apêndice C — Conversão de coordenadas e glossário

- **Jogo → Blender:** `x_b = x`; `y_b = -z`; `z_b = y`.
- **Blender → jogo:** `x = x_b`; `z = -y_b`; `y = z_b`.
- **Exemplo:** a rua Blender `y=-20..-12` → jogo `z=+12..+20`; a praça Blender `y=23..28` → jogo `z=-28..-23`; o mirante Blender `x=28, y=24` → jogo `x=28, z=-24`.
- **Glossário:** *laje* = terraço de cobertura, plano, com parapeito; *ladeira* = rampa/escadão de serviço; *viela* = passagem estreita plana; *beco* = passagem estreita, aqui usado para a escadaria central; *gully* = canaleta/faixa de mata entre espigões; *espigão* = finger ridge; *site* = ponto de captura; *power position* = posição forte, não capturável.

## Apêndice D — Números atuais x propostos

| Item | Atual (código) | Proposto | Delta |
|---|---|---|---|
| Rua | 8 m asfalto + 2 m calçada, reta, y=0 | 7 m + 1,2 m, S-curve, y=0 (P0) / 0–3 m (P1) | −1 m, curva, −0,8 m calçada |
| Beco | 3,2 m corredor / 2,4 m visível, 6 lances, z=11,5..−23, y=0..9 | 2,6 m visível / 2,0 m livre, 9 lances, z=13..−20, y=0..9 | +3 lances, −0,6 m, +1,5 m comprimento |
| Praça | 60×5 m, quadra 11,6×7,8, fonte r=2,7 | 30×14 m, sem quadra, fonte r=3,0 | −30 m largura, +9 m profundidade |
| Mirante | x=27,8, z=−24, y=9 | x=16..34, z=−62..−50, y=21 | +12 m altura, +26 m norte |
| Morro | 7 tiers ×5,9 m, x±34, y=12..30 | 3 espigões/2 gullies, 4–5 tiers, x±40, y=9..21 | −2 tiers, +6 m largura, −9 m altura |
| Cristo | x=181, escala 0,34, crista verde | x=150, cone r=45, h=34, 140–180 casas | −31 m, morro denso |
| Spawns atk | x±18, z=34, y=0 | x±30, z=37,5, y=0 | +3,5 m, +12 m largura |
| Spawns def | x−12..+4, z=−21..−17, y=8,94 | x±10, z=−36..−38, y=12,5 | +3,5 m altura, +19 m norte |
| Site A | (1, 27, 0,14) | (2, 17, 0,14) | −10 m z |
| Site B | (−4, −18, 9,01) | (1, −27, 9,0) | −9 m z |
| Casas visíveis | ~326 | 450–550 (LOD) | +40–70% |
| Detalhadas/entráveis | 15 / 12 | 40–60 / 8–12 | + |
| Tris/draws | 301k/96 | ≤350k/≤110 | +16%/+15% |
| Vistas | 25 | 25 + 10 comparações | +10 |

## Apêndice E — Referências internas

- `docs/favela/COMPARACAO-VIDEO.md` — análise antiga (útil para beco/fios/materiais; a planta foi superada).
- `docs/favela/CRITICA-2026-12-06-J.md` — estado da arte/parecer.
- `docs/favela/PLANO-K.md` — polimento de arte (nuvens, hera, poças, fonte, soldado); **não** resolve a planta.
- `docs/favela/CRITERIOS.md`, `REFERENCIAS.md`, `CREDITOS-MODELOS.md`.
- `tools/favela/build_map.py` — layout L29–50; `ground` L190–294; `street_wall` L297–373; `terraces` L608–655; `beco` L658–899; `houses` L1091–1185; `plaza` L1716–1884; `morro` L1888–2120; `backdrop` L2432–2780; `render_views` L3108–3127.
- `tools/favela/export_game.py` — bounds/spawns/sites/floorAt L22–136.
- `src/world/FavelaData.js` — dados gerados; `favelaFloorAt` L749+.
- Frames em `renders/favela/video_ref/`; vistas em `renders/favela/views_K/`.

---

*Plano de layout — 06/12/2026. Nenhum código, asset, `.blend`, GLB, colisor, spawn ou render foi alterado. As coordenadas são proposta; a implementação deve validar altura, colisão e navmesh antes de fechar o snapshot.*
