# COMPARAÇÃO COM OS VÍDEOS — FAVELA SHADOW-OPS

> **Atualização 06/12/2026 — revisão J (pós-I):** o mapa J5 adensou a encosta — costa oeste com **3 fileiras de casas**, montanha NW **subdividida**, barrancos e vegetação de encosta; as 4 torres altas da rua saíram. O céu encoberto frio continua. São **25 vistas** em `renders/favela/views_J/`; GLB **301.560 tris / 96 draws / 37,4 MB**, QA **36 PASS / 0 WARN / 0 FAIL**. O `assets/maps/favela.glb` servido agora é **byte a byte o do snapshot** (SHA `6755841A…`, 39.253.408 B). Snapshot em `renders/favela/critique_J/`; parecer J em `docs/favela/CRITICA-2026-12-06-J.md` (a produzir).
>
> **Atualização 06/12/2026 — revisão I (pós-parecer H):** o beco mantém 6 lances de 8 degraus e a fiação A-01; a praça ganhou fonte em 3 níveis, água escura e sem jatos; o Cristo caiu para 2.400 tris, ficou de frente para o mirante e menor no quadro; a rua continua a leste até x=96 com postes/fios e casario; a vegetação da praça foi reorganizada e as colunas centrais das lojas saíram. O céu agora é encoberto frio, o que muda a leitura de todas as 25 vistas. **O `assets/maps/favela.glb` servido ainda era o G e foi recopiado do test I10** (SHA `E1F5750C…`); QA **36 PASS / 0 WARN / 0 FAIL**; GLB **317.802 tris / 96 draws / 38,5 MB**. Renders em `renders/favela/views_I/`; snapshot `renders/favela/critique_I/`. O parecer H (média 7,6) está em `docs/favela/CRITICA-2026-12-06-H.md`; o parecer I em `docs/favela/CRITICA-2026-12-06-I.md`.
>
> **Atualização 06/12/2026 — revisão H (pós-G-01 a G-04):** o beco mantém 6 lances de 8 degraus (2,4 m visíveis, offsets de ±0,30 m, paredes de tijolo, corrimão de tubo enferrujado e entulho) e a fiação A-01 continua com 4 fios por vão, drops e transformador. A H fechou os quatro bloqueadores da G (mão de apoio, mirante, CB750 e granada), refez o interior do quiosque, clareou a fumaça da explosão e corrigiu 4 dos 5 spawns da Polícia, que olhavam para a parede. QA: **36 PASS / 0 WARN / 0 FAIL**; GLB **319.512 tris / 96 draws / 39,0 MB**. Renders finais em `renders/favela/views_H/` (25 vistas); snapshot em `renders/favela/critique_H/`. A nota **7,0/10** e os quatro bloqueadores da G estão em `docs/favela/CRITICA-2026-12-06-G.md`; o parecer H está em `docs/favela/CRITICA-2026-12-06-H.md`.

> **Snapshot avaliado:** `renders/favela/views_H` (06/12/2026)
> **Referência principal:** `SugDLy7Zwos.mp4` (guia do mapa, 471 s)
> **Referência secundária:** `-OSXjP0xSuA.mp4` (Squad/Favela, 259 s)
> **Apoio pontual:** `DXD8jTH1q1U.mp4` (956 s) e `gp4-IKq9uOg.mp4` (677 s)
> **Escopo:** auditoria de arte comparativa. Nenhum código, asset, `.blend`, colisor ou mapa foi alterado.
> **Regra de evidência:** só afirmo o que está visível nos frames. O que não aparece está marcado como **não confirmado**.

---

## 0. Veredito em 10 linhas

O mapa tem **estrutura, densidade e intenção** — não é uma favela vazia nem um diorama genérico. O beco tem ponte, rocha, varal e grafite; a rua tem carros reais, bar, pneus e caixotes; a praça tem fonte, quadra e gols; o Cristo existe e a paleta está na família certa.

O problema é de **linguagem**: o conjunto ainda lê como **“favela cenográfica limpa”**, enquanto os vídeos mostram uma favela **crua, remendada, elétrica e irregular**. As três quebras mais evidentes são:

1. **Beco/escadaria:** 3,2 m nominais, 3 lances alinhados de 16 degraus, piso claro e corrimão de metal preto/madeira. A referência é uma escada de **1,5–2,0 m**, concreto bruto, cano galvanizado enferrujado, entulho e curvas.
2. **Topo e fiação:** faltam **fios em spaghetti**, pratos, varais, caixas d'água em suportes e telhados de zinco. É o item de maior impacto por menor custo.
3. **Silhueta:** o morro virou **7 terraços rochosos com fileiras de casas** e o Cristo está num **morro verde com palmeiras**. A referência é uma **encosta urbanizada irregular**, com o Cristo **distante** sobre um morro denso.

**Aderência comparativa estimada: 6,5/10.** Não é a nota técnica da crítica E; é aderência à linguagem visual dos vídeos. **Meta:** 8,0–8,5 com as rodadas 1–4, sem refazer o mapa.

### As 8 alavancas de maior retorno

| # | Alavanca | Por que |
|---|---|---|
| 1 | Refazer a linguagem do beco/escada | É a vista mais “favela” do mapa e a que mais destoa |
| 2 | Adensar fios, postes e topo das casas | Barato, visível de longe e ausente na referência |
| 3 | Sujar a rua e irregularizar os carros | Hoje parece rua de subúrbio arrumada |
| 4 | Quebrar os terraços do morro | A escarpa atual lê como fortaleza |
| 5 | Afastar/escurecer o Cristo e urbanizar o morro | Hoje o Cristo parece um monumento de praça |
| 6 | Recentrar a praça na fonte | A quadra domina; a fonte é pequena |
| 7 | Reduzir placas limpas e reboco uniforme | Assinatura de “kit” e não de uso real |
| 8 | Camadas de céu, bruma e sombra | O rosa uniforme e as nuvens-blob achatam tudo |

---

## 1. Corpus, método e limites

### 1.1 Frames extraídos

| Vídeo | Duração | Frames | Intervalo | Cobertura | Uso |
|---|---:|---:|---:|---|---|
| `SugDLy7Zwos.mp4` | 471,4 s | 59 (`sug_0001`–`sug_0059`) | 8 s | 0–464 s | Referência principal |
| `-OSXjP0xSuA.mp4` | 259,4 s | 22 (`osx_0001`–`osx_0022`) | 12 s | 0–252 s | Referência secundária |
| `DXD8jTH1q1U.mp4` | 956,1 s | 11 (`dxd_0001`–`dxd_0011`) | 90 s | 0–900 s | Apoio: terra/valão/vegetação |
| `gp4-IKq9uOg.mp4` | 676,8 s | 8 (`gp4_0001`–`gp4_0008`) | 90 s | 0–630 s | Apoio: ladeira/terra vermelha |

- **100 frames** no total (81 principais + 19 de apoio), todos em `renders/favela/video_ref/`, e **4 contact sheets**: `sug_sheet.jpg`, `osx_sheet.jpg`, `dxd_sheet.jpg`, `gp4_sheet.jpg`.
- Extração com `ffmpeg -ss <t> -i <vídeo> -frames:v 1 -vf scale=1280:-1 -q:v 3`, sem recodificar o vídeo inteiro.
- **Mapa de tempo:** `sug_NNNN ≈ (N−1)×8 s`; `osx_NNNN ≈ (N−1)×12 s`; `dxd_NNNN ≈ (N−1)×90 s`; `gp4_NNNN ≈ (N−1)×90 s`.
- O `-ss` antes do `-i` pode cair no keyframe anterior: os tempos têm **±1–2 s** de tolerância. Os valores neste documento são aproximados (`≈`).

### 1.2 Prints atuais usados

`aerial.png`, `beco_up.png`, `beco_mid.png`, `beco_down.png`, `street_wide.png`, `street_bar.png`, `plaza.png`, `mirante.png`, `mirante_cristo.png`, `_all_sheet.png`. Interiores foram consultados só para contexto; não entram no escopo desta comparação.

### 1.3 Método

1. As contact sheets foram usadas para localizar os trechos de gameplay; menus, tutorial e telas de loading foram descartados.
2. Cada frame citado foi aberto em 1280 px e comparado com o print correspondente, no mesmo tipo de enquadramento (rua, escada, laje, praça, horizonte).
3. O código foi consultado apenas para **localizar a causa** e indicar arquivo/função — nunca como prova visual.
4. Onde o elemento não aparece com clareza, está escrito **não confirmado**; não preenchi lacuna com imaginação.

### 1.4 Limites

- **SUG:** é um guia de mapa, com menus longos e outras áreas (orla, prédios altos). Só os trechos de favela a partir de ~240 s foram usados como prova. `sug_0043` tem metade da tela coberta pelo mapa; `sug_0055` tem uma parede amarela em primeiro plano. Nesses casos, usei só a metade livre.
- **OSX:** tem overlay de streamer, chuva e cenas de combate. A chuva foi usada como referência de **material molhado/musgo**, não como pedido de clima permanente.
- **DXD/GP4:** são apoio, não prova principal. Não usei DXD para afirmar que a referência tem valão; usei só para textura de água barrenta/vegetação.
- **Resolução:** 1280 px e compressão JPEG escondem fios finos, pratos e pequenos detalhes. Alguns itens podem existir e não serem legíveis; por isso a categoria **parcial** é frequente.
- **Não avaliado aqui:** performance, colisão, interiores, jogabilidade e orçamento de tris. Isso é escopo da crítica E.

---

## 2. O que os vídeos mostram

### 2.1 SUG — guia do mapa (referência principal)

| Trecho | Frames | O que aparece | Como usar |
|---|---|---|---|
| 0–56 s | `sug_0001`–`sug_0008` | Interior vermelho, ruas, becos, carros; trechos de apresentação | Só paleta e sujeira; não é a área principal |
| 64–232 s | `sug_0009`–`sug_0030` | Menus, loading, tutorial, HUD | Descartado |
| 240–320 s | `sug_0031`–`sug_0040` | Orla com calçada portuguesa (`0033`), escadaria de favela (`0037`), rua e carros | Calçada, escada, largura, corrimão |
| 328–376 s | `sug_0041`–`sug_0048` | Mirante/parapeito, portão de metal, palmeira, vegetação, prédios altos (`0043`) | Mirante, muro, vegetação, contexto urbano |
| 384–464 s | `sug_0049`–`sug_0059` | Rua principal, fachadas comerciais, carros, caminhão, pneus, fios, lona, favela subindo o morro, nuvens (`0059`) | Rua, fios, topo, silhueta, atmosfera |

**Leitura do SUG:** a favela é **estreita, sombreada e remendada**. A escadaria (`sug_0037`) tem cano galvanizado enferrujado em dois níveis, degraus de concreto gastos, paredes de concreto/tijolo com marcas de uso e largura para **uma pessoa com arma**, não para três. A rua (`sug_0059`) tem **fios em camadas**, poste com transformador, lona azul, carros velhos, caminhão, pilhas de pneus e casas subindo o morro em blocos irregulares. A orla (`sug_0033`) mostra a **calçada portuguesa em ondas** — mas é outra área do mapa, não a viela.

### 2.2 OSX — Squad/Favela (referência secundária)

| Trecho | Frame | O que aparece | Como usar |
|---|---|---|---|
| ≈72 s | `osx_0007` | Cristo distante no topo de um morro **coberto de casas**, com mato alto em primeiro plano | Escala/distância do Cristo e silhueta do morro |
| ≈84 s | `osx_0008` | Viela de ~1,2–1,8 m entre parede azul e porta metálica enferrujada; cerca ondulada, mato, piso molhado | Largura, materiais, ferrugem, umidade |
| ≈96 s | `osx_0009` | Praça com **fonte de três níveis**, faixa de azulejo azul, prédio verde, piso com faixa verde, chuva | Praça/fonte, piso, paleta |
| ≈108–132 s | `osx_0010`–`osx_0012` | Muros de tijolo, becos, grafite, piso molhado | Materiais e sujeira |
| ≈144–180 s | `osx_0013`–`osx_0016` | Vielas, lajes com parapeito de tijolo, piso de tijolo molhado, telhado de zinco, pratos, casario denso | Laje, topo, zinco, parapeito |
| ≈192–228 s | `osx_0017`–`osx_0020` | Muros altos, mural, laje, vista de rua | Grafite, escala, silhueta |

**Leitura do OSX:** a paleta é **dessaturada e úmida**; o tijolo aparente domina; as lajes têm **piso de tijolo/tile sujo**, parapeito de tijolo e **pratos/antenas/zinco**. O Cristo é **pequeno no quadro** e está sobre um morro **urbanizado**, não sobre um morro verde de jardim. A praça é **uma praça de fonte**, não uma quadra esportiva.

### 2.3 Apoio DXD/GP4

- `dxd_0010` (≈810 s): água barrenta e vegetação densa. Serve para **material de valão**, não como prova de que o mapa de referência tem valão.
- `gp4_0002`/`gp4_0003` (≈90/180 s): estrada de **terra vermelha**, muros de contenção, mata. Serve para terra vermelha e vegetação de encosta.
- `sug_0031` (≈240 s): aéreo lavado de orla com **estrada de terra vermelha** e mar. Serve para terra vermelha; **não** serve para pedir litoral no nosso mapa.

---

## 3. O que o nosso mapa já acerta

1. **Densidade e silhueta:** o `aerial.png` mostra ~326 casas visíveis (15 detalhadas + ~311 de fundo), 2–3 pavimentos, lajes, tanques e palmeiras. Não é um quarteirão vazio.
2. **Beco com intenção:** `beco_up/mid/down` têm ponte de madeira, ombreiras de rocha, portas, janelas, hera, vasos, tarp e grafite `KZ`. Não é um corredor liso.
3. **Rua com conteúdo:** `street_wide` e `street_bar` têm modelos reais (Uno, Kombi, Fusca, Chevette, CB750), bar, dumpsters, pneus, caixotes, botijões, barraca e pôsteres.
4. **Praça com programa:** `plaza.png` tem fonte, quadra, dois gols com malha, cones, bola, grafite, hera, varais e bancos.
5. **Paleta na família certa:** tijolo, concreto, teal, amarelo e rosa desbotado; golden hour do SUG (`0033`/`0055`) está próxima.
6. **Cristo existe e lê como estátua:** `mirante_cristo.png` mostra corpo, pedestal e silhueta; é uma evolução em relação ao crucifixo da crítica E.
7. **Casas entráveis:** portas, janelas, ar-condicionado, medidores e interiores existem; a base é boa.
8. **Escala de jogo:** a rua e o beco são navegáveis; o problema é de **leitura visual**, não de colisão.

---

## 4. Diagnóstico elemento por elemento

### 4.0 Quadro-resumo

| Elemento | Referência | Nosso | Status |
|---|---|---|---|
| Largura do beco | 1,5–2,0 m (`sug_0037`, `osx_0008`) | 3,2 m nominais; 2,25–2,45 m nos estreitamentos (`beco_up/mid`) | **Reprova** |
| Traçado | curvas, patamares, casas encostando | 3 lances alinhados, ~28 m de eixo | **Reprova** |
| Degraus | concreto cru, gasto, remendado | 3×16 iguais, piso claro e uniforme (concreto light) | **Reprova** |
| Corrimão | cano galvanizado enferrujado, 2 níveis | metal preto + madeira, perfil “design” | **Reprova** |
| Paredes do beco | tijolo aparente, colunas, umidade | concreto/reboco claro; tijolo no andar superior | **Parcial** |
| Piso/sujeira | manchado, entulho, mato | concreto limpo, poucos props | **Reprova** |
| Rua | 6–7 m, carros irregulares, caminhão | 8 m, 7 carros + 1 moto, quase todos na mesma fila | **Parcial** |
| Calçada | calçada portuguesa em trecho, meio-fio gasto | concreto + faixa verde-menta | **Parcial** |
| Fios | spaghetti, 4–6 por poste | 1–2 linhas, poucos drops | **Reprova** |
| Topo | pratos, varal, tanques, zinco | tanques e antenas; poucos pratos/varal | **Parcial** |
| Morro | encosta urbanizada irregular | 7 terraços rochosos + fileiras | **Reprova** |
| Cristo | distante, sobre morro denso | próximo, morro verde com palmeiras | **Reprova** |
| Praça | fonte de 3 níveis como foco | quadra + fonte pequena | **Reprova** |
| Luz/céu | nublado quente / golden hazy | rosa uniforme, nuvens-blob | **Parcial** |
| Vida | marcas de uso, objetos | limpo, “montado para foto” | **Parcial** |
| Valão | **não confirmado** nos vídeos principais | ausente | **Não confirmado** |

### 4.1 Beco e escadaria

**Referência.** `sug_0037` (≈288 s) mostra uma escada de favela com **1,5–2,0 m** de largura, cano galvanizado enferrujado, degraus de concreto gastos e paredes que encostam. `osx_0008` (≈84 s) mostra uma viela ainda mais estreita, com porta metálica e cerca ondulada. Em ambas, o eixo **não é um corredor reto**: as casas avançam, os patamares mudam de largura e o olhar é quebrado a cada lance.

**Nosso.** `BECO_W = 3.2` (`build_map.py` L41); 3 lances de 16 degraus (`STEPS=16`, `RISE=0.1875`, `RUN=0.30`) com patamares de ~6–7 m. O código já tenta quebrar o eixo com ombreiras de rocha (`P.rock_outcrop` em `beco()`), mas os lances continuam **centrados e alinhados**; a leitura final é de um corredor de ~3 m com pedras encostadas. `beco_up` e `beco_mid` confirmam: piso claro, corrimão preto/madeira, placas de comércio, vasos e pouca sujeira.

**Leitura.** O esforço de quebra existe, mas foi anulado pela **largura nominal** e pela **repetição dos lances**. Não é preciso estreitar o colisor para 1,5 m (isso quebraria o gameplay); é preciso **mover o eixo** dos lances, variar a largura útil entre 2,2 e 2,8 m e criar um beco secundário de 1,8–2,2 m para a leitura de aperto.

**Ação.** Reduzir a largura visual para 2,6–2,8 m; deslocar cada lance 0,6–1,2 m em X; criar 5–7 lances curtos com patamares de 1,5–3,0 m; adicionar um beco lateral estreito; manter 2,2 m livres para colisão.

### 4.2 Paredes, piso e sujeira do beco

**Referência.** Tijolo aparente em altura total, colunas e vigas de concreto marcadas, base úmida com musgo, reboco caindo em placas, entulho, sacos, madeira, latas e mato nas juntas (`sug_0037`, `osx_0008`, `osx_0016`). O chão é **concreto manchado**, com remendos, cascalho e poças secas.

**Nosso.** `beco_wall()` (L507) usa `concrete_form` + reboco claro + manchas de tijolo em decalque; o resultado em `beco_up/mid` é uma parede **lisa e clara**, com tijolo só no andar superior. O piso é concreto claro, com poucas poças e vasos; não há entulho no caminho. As placas `SALÃO`, `TABACARIA`, `FARMÁCIA`, `PADARIA` e `CASA DO PÃO` dão um ar de **rua comercial limpa**, não de escadaria residencial.

**Leitura.** O maior ofensor não é a geometria: é a **limpeza**. A referência é suja de forma estrutural (umidade, remendo, entulho), não de forma decorativa (vaso, hera, plaquinha).

**Ação.** Aumentar tijolo aparente full-height; expor colunas/vigas; escurecer a base com umidade/musgo; substituir metade dos vasos por entulho; remover 80% das placas do beco; adicionar 3–5 clusters de lixo por lance.

### 4.3 Rua, calçada e carros

**Referência.** `sug_0059` (≈464 s): rua estreita, asfalto/concreto sujo, carros velhos estacionados de qualquer jeito, **caminhão**, pilhas de pneus, lona azul, poste com transformador, fios em camadas e casas subindo o morro. `sug_0055` (≈432 s): carros encostados, calçada estreita, muro amarelo, serra ao fundo. `sug_0033` (≈256 s): calçada portuguesa em ondas na orla.

**Nosso.** `street_wide` tem 8 m de asfalto escuro, 7 carros + 1 moto quase todos na mesma fila, faixa verde-menta no meio-fio, bar limpo, palmeiras e poucos fios. A calçada é concreto liso; a textura `mosaic_wave.png` existe, mas **não é usada** em `build_map.py` (e `housegen.mosaic_skin` L360 está sem chamada).

**Leitura.** A rua é **larga e arrumada demais**. O problema não é só a textura: é a **distribuição** — quase todos os veículos na mesma fila, nenhum caminhão, a moto do código (CB750) não se lê no enquadramento, nenhum carro em cima da guia, nenhuma pilha de pneus no enquadramento.

**Ação.** Estreitar visualmente para 7,0–7,5 m (ou manter 8 m e encostar carros/props); adicionar caminhão, garantir a moto no enquadramento, carro encostado/coberto; sujar asfalto com óleo, remendo e terra; aplicar calçada portuguesa num trecho de praça/largo, não na rua inteira; apagar o verde-menta e usar meio-fio gasto.

### 4.4 Fios, postes e topo das casas

**Referência.** `sug_0059` é o melhor exemplo: **4–6 fios por poste**, drops para as casas, transformador, emaranhado, fios atravessando a rua e o beco. `osx_0016` (≈180 s) mostra **pratos**, antenas, telhado de zinco, caixa d'água e varal na laje. `osx_0009` mostra a fiação discreta, mas o topo é limpo demais para ser o padrão.

**Nosso.** `props.pole()` (L470) cria poste com transformador em 1/3 dos casos; `props.wire()` (L483) cria uma catenária fina. `street_props` tem um “fio longitudinal” e a praça tem 2 fios. Nos prints, vê-se **1–2 linhas** por poste; não há emaranhado, drops, pratos visíveis ou varal em quantidade. As casas detalhadas têm `sat_dish`, `antenna`, `clothesline` (`housegen.py` L497–511), mas as **311 casas de fundo** (`props.background_house` L939–953) só têm tanque e mastro de antena.

**Leitura.** É o gap de **maior impacto por menor custo**. Fios e topo são a assinatura visual da favela e estão quase ausentes no aéreo.

**Ação.** Adicionar 4–6 fios por poste, 2–4 drops por casa, 1 transformador visível por quadra; pratos (8–12 tris) e varal (2 quads) nas casas de fundo; 2 tanques por laje em 30% das casas; telhado de zinco em 20–30% do fundo.

### 4.5 Morro, encosta e casario de fundo

**Referência.** `osx_0007` (≈72 s): morro **coberto de casas**, silhueta irregular, vegetação entre os blocos, Cristo no topo. `sug_0059`: casario sobe a encosta em degraus **não uniformes**, com lajes, tanques, fios e mata. `osx_0016`: lajes com parapeito de tijolo, zinco, pratos.

**Nosso.** `morro()` (L1753) cria **7 terraços** de 5,9 m de profundidade, com face contínua de `concrete_form` + `rock`, subindo 3 m por terraço, e fileiras de `background_house` em cada patamar. No `aerial.png`, isso lê como **fortaleza de pedra com casas enfileiradas** — exatamente o que a crítica E já apontou, e o vídeo confirma. `background_district()` (L1951) organiza 311 casas em fileiras ao sul, laterais e platô, com rotação só 0°/90°.

**Leitura.** O problema é de **sistema**: terraços contínuos + fileiras + pouca vegetação = fortaleza. Não adianta trocar a textura do muro; é preciso quebrar a **geometria** e a **distribuição**.

**Ação.** Passar de 7 para 3–4 patamares irregulares, com profundidades 3–8 m e alturas 1,5–4 m; segmentar os muros de contenção (concreto, pedra, tijolo) e cobrir 60–80% com vegetação; deixar casas “transbordarem” a borda; variar alturas (20% térreas, 5% 4 andares), recuos, rotações de 15° e vazios com mata; adicionar escadarias/passagens entre patamares.

### 4.6 Cristo, serra e mirante

**Referência.** `osx_0007`: Cristo **distante**, pequeno no quadro (~6% da altura), sobre um morro **densamente urbanizado**, com mata e névoa. `sug_0043`: mirante com **parapeito contínuo**, portão de metal, palmeira e vegetação, olhando para prédios altos. O mirante é **uma borda com vista**, não um corredor.

**Nosso.** `mirante_cristo.png`: o Cristo ocupa **~25–30% da altura do quadro**, em um morro **verde liso com palmeiras**, sobre pedestal branco visível. `mirante.png`: a “vista” é a praça/quiosque, sem parapeito em primeiro plano; o mirante não se lê como mirante. Em `build_map.py`, o Cristo está em `x=181`, a ~180 m do núcleo, na crista da serra leste (L2330–2343), e o `morro` tem palmeiras a cada patamar (L1819–1831).

**Leitura.** O Cristo não é “pequeno demais”: é **perto demais, limpo demais e no morro errado**. Na referência, ele é um **marco distante**; aqui, é um **monumento de praça**. O mirante também precisa de **enquadramento**: parapeito, banco, vegetação e vista.

**Ação.** Afastar o Cristo para `x≈270–300`, sobre uma crista **escura e urbanizada**; remover palmeiras do morro do Cristo; enterrar/esconder o pedestal; adicionar névoa e contraluz; abrir o mirante com parapeito de 1,05 m, banco e moldura de vegetação; garantir que a câmera do mirante veja o casario e o Cristo, não o quiosque.

### 4.7 Praça e fonte

**Referência.** `osx_0009` (≈96 s): **fonte de três níveis** (~5–6 m de diâmetro), faixa de azulejo azul, prédio verde ao fundo, piso com faixa verde, bancos, chuva. A fonte é **o ponto focal**; não há quadra dominando.

**Nosso.** `plaza.png`: quadra de futsal em primeiro plano, dois gols (malha branca rígida), cones, bola, linhas brancas; a fonte (`P.fountain(0, 25.3, Z3, r=1.85)`) fica atrás, pequena. A quadra ocupa a maior parte da praça; a fonte é um objeto secundário. `P.fountain` (L498) tem 2 níveis e 3,7 m de diâmetro; a referência tem 3 níveis e ~5–6 m.

**Leitura.** A praça tem **programa demais** para o espaço. A referência é uma praça de **fonte e convivência**; a nossa é uma **quadra com fonte decorativa**.

**Ação.** Se a quadra for requisito de gameplay, reduzi-la a um campinho no lado leste, com um gol e linhas gastas; recentrar a praça na fonte, aumentar para `r≈2.8–3.2`, 3 níveis e faixa azul; adicionar 6 bancos voltados para a fonte, 3 palmeiras e piso com faixa verde/portuguesa.

### 4.8 Luz, céu e paleta

**Referência.** `sug_0059`: céu **azul-acinzentado com camadas de nuvem**, sol baixo quente, bruma; `sug_0033`: rosa/laranja de fim de tarde, mas com **gradiente e nuvens reais**; `osx_0009`: overcast cinza, úmido. A paleta é 70% terra/tijolo/concreto, 25% pastel desbotado, 5% cor saturada.

**Nosso.** `setup_world()` (L2445) usa `sky_pano4` + gradiente salmão (mix 0,45), sol em `(72°, 0, -55°)`, exposure 0,95, AgX Punchy. O resultado no `aerial` e `street_wide` é **rosa uniforme com nuvens-blob** e sombras duras. A paleta do casario detalhado (`housegen.PAINTS` L37) é quase toda pastel; o morro usa 5 de 9 mats pastel.

**Leitura.** O golden hour está certo; a **atmosfera** está errada. Falta camada de nuvem, bruma úmida e sombra suave; sobra rosa e pastel.

**Ação.** Reduzir o mix salmão para 0,25–0,30; adicionar nuvens em 2–3 camadas com base cinza; baixar exposure para 0,75–0,85; aumentar haze a partir de 80–100 m; dessaturar 15–25% dos pastéis; usar mais tijolo/concreto/reboco sujo no núcleo e no morro.

### 4.9 Valão, terra vermelha e vegetação

**Valão — não confirmado.** Os dois vídeos principais **não mostram um valão com clareza**. `dxd_0010` (apoio) mostra água barrenta e vegetação, mas é outro mapa/gameplay. Portanto: **não adicionar valão nesta rodada**; se o layout pedir, tratar como P3 e validar com o design. Não usar DXD como prova direta.

**Terra vermelha — confirmada como linguagem.** `sug_0031` mostra estrada de terra vermelha na encosta; `gp4_0002/0003` mostram ladeira de terra, muros de contenção e mata. No nosso `aerial`, o chão é cinza/bege; a terra vermelha está só em comentários do `ground()` (L267) e não aparece. **Ação:** reforçar terra vermelha em taludes, lote vazio, beira de rua e base do morro; adicionar mato alto e bananeiras densas.

**Vegetação — parcial.** Temos palmeiras, bananeiras, mangueiras, hera e capim, mas o aéreo mostra **grandes faces de rocha nua** e pouca vegetação entre as casas. **Ação:** cobrir 60–80% das faces do morro com mata/trepadeira; adensar mato nas juntas, base de muro e terrenos vazios; reduzir palmeiras “de jardim” no morro.

---

## 5. Blocos priorizados

**Prioridade:** P0 = próximo ciclo, quebra a leitura; P1 = alto impacto visual; P2 = polimento; P3 = opcional/condicionado.
**Impacto:** 1–5. **Esforço:** S (< 0,5 dia), M (0,5–2 dias), L (> 2 dias).

### 5.1 REMOVER

| ID | Remover | Evidência | Onde | Pri | Imp./Esf. |
|---|---|---|---|---|---|
| R-01 | Placas de comércio limpas dentro do beco (`SALÃO`, `TABACARIA`, `FARMÁCIA`, `PADARIA`, `CASA DO PÃO`) | `sug_0037` não tem loja na escada; `osx_0008` é residencial | `build_map.beco_wall_dressing` / `beco()` (`sign_mat`) | P0 | 5 / S |
| R-02 | Corrimão de madeira + metal preto “design” | `sug_0037`: cano galvanizado enferrujado, 2 níveis | `build_map.wood_rail` (L119), `metal_rail` (L132), chamadas L680/704/746 | P0 | 4 / S |
| R-03 | Degraus de piso claro e uniforme (concreto light) | `sug_0037`: concreto cru, gasto, remendado | `housegen.stair` (L332) + `step_mat="concrete_light"` | P0 | 4 / M |
| R-04 | Excesso de reboco claro uniforme no beco | `sug_0037`, `osx_0008`: tijolo aparente e base úmida | `build_map.beco_wall` (L507) | P0 | 5 / M |
| R-05 | Quadra completa + segundo gol dominando a praça | `osx_0009`: praça de fonte, sem quadra | `build_map.plaza` (L1625–1635) | P1 | 4 / M |
| R-06 | Palmeiras e vegetação “de jardim” no morro do Cristo | `osx_0007`: morro denso, sem palmeiras | `build_map.morro` (L1819–1831) | P1 | 3 / S |
| R-07 | Nuvens-blob e rosa uniforme | `sug_0059`: nuvens em camadas; `osx_0009`: overcast | `build_map.setup_world` (L2445) | P2 | 3 / M |
| R-08 | Remendos/tampas circulares perfeitos no asfalto | `sug_0055`: asfalto remendado, sem círculos | `build_map.ground` (L212–245) | P2 | 2 / S |
| R-09 | Placas/pôsteres legíveis e “vetoriais” | `sug_0055`, `osx_0019`: cartazes gastos/sobrepostos | `props.sign` (L594), texturas de sign | P2 | 2 / S |

### 5.2 ADICIONAR

| ID | Adicionar | Evidência | Onde | Pri | Imp./Esf. |
|---|---|---|---|---|---|
| A-01 | Fios: 4–6 por poste, drops, transformador, travessias no beco | `sug_0059`, `sug_0055` | `props.pole` (L470), `props.wire` (L483), `street_props` (L1576), `plaza` (L1647) | P0 | 5 / M |
| A-02 | Entulho/lixo: sacos, madeira, latas, móveis, restos de obra | `sug_0037`, `sug_0059`, `osx_0016` | `props.trash` (L409), `beco()`, `street_props` | P1 | 4 / S |
| A-03 | Pilhas de pneus e peças de carro no enquadramento | `sug_0059` (primeiro plano) | `props.tire_stack` (L361) | P1 | 3 / S |
| A-04 | Calçada portuguesa em trecho de praça/largo | `sug_0033` | `build_map.ground` (L187), `mosaic_wave.png`, `housegen.mosaic_skin` (L360, sem uso) | P1 | 4 / M |
| A-05 | Terra vermelha + mato alto em taludes e vazios | `sug_0031`, `gp4_0002/0003` | `ground` (L267), `morro` | P1 | 4 / M |
| A-06 | Pratos, varal e mais toldos visíveis nas casas de fundo | `osx_0016`, `sug_0059` | `props.background_house` (L939–953), `housegen.sat_dish` (L497), `clothesline` (L511) | P1 | 4 / S–M |
| A-07 | Caixas d'água em suportes, pretas/brancas, mais visíveis no topo | `osx_0016`, `sug_0059` | `props.background_house`, `housegen.water_tank` (L487) | P1 | 3 / S |
| A-08 | Portões/chapas onduladas enferrujadas | `osx_0008` | `props`/`housegen` (portas, cercas) | P1 | 3 / S |
| A-09 | Muros de tijolo aparente full-height + colunas/vigas | `sug_0037`, `osx_0008` | `beco_wall` (L507) | P0 | 5 / M |
| A-10 | Umidade/musgo/escorrimento na base das paredes | `osx_0008`, `osx_0016` | `beco_wall`, `vines_x/y`, `stain_*` | P1 | 3 / S |
| A-11 | Grafite grande/mural + tags sobrepostas | `osx_0019`, `sug_0055` | `core.graffiti_*`, `housegen` | P1 | 3 / S |
| A-12 | Fonte de 3 níveis com faixa de azulejo azul | `osx_0009` | `props.fountain` (L498), `plaza` | P1 | 4 / M |
| A-13 | Mirante com parapeito, banco e vista | `sug_0043` | `build_map.terraces` (L623), `plaza` | P1 | 3 / M |
| A-14 | Barracas/toldos/lonas remendadas | `sug_0059` | `props.awning` (L1080), `build_map.barraca` (L1270) | P1 | 3 / S |
| A-15 | “Vida” sem NPC: cadeiras, vasos, brinquedos, bicicletas | `sug_0055` | `props` variados | P2 | 3 / S |
| A-16 | Torres altas visíveis no horizonte do mirante (já existem; reposicionar/garantir leitura) | `sug_0049` | `props.highrise` (L877), `backdrop` L2309 | P2 | 2 / S |

### 5.3 CORRIGIR

| ID | Corrigir | Evidência | Onde | Pri | Imp./Esf. |
|---|---|---|---|---|---|
| C-01 | Largura do beco: 3,2 m → leitura de 2,6–2,8 m (2,2 m livre) | `sug_0037`, `osx_0008` | `build_map.py` L41 (`BECO_W`) | P0 | 5 / M |
| C-02 | 3 lances alinhados → 5–7 lances com offsets/curvas | `sug_0037` | `build_map.beco()` (L663) | P0 | 5 / L |
| C-03 | 3×16 degraus iguais → variação de rise/run, patamares e remendos | `sug_0037` | `housegen.stair` (L332), chamadas L677/701/725 | P0 | 4 / M |
| C-04 | Corrimão → cano galvanizado enferrujado, 2 níveis, fixado na parede | `sug_0037` | `wood_rail`/`metal_rail` | P0 | 4 / S |
| C-05 | Paredes → tijolo aparente, colunas/vigas, base úmida | `sug_0037`, `osx_0008` | `beco_wall` (L507) | P0 | 5 / M |
| C-06 | Piso do beco → manchas, remendos, cascalho, mato, entulho | `sug_0037`, `osx_0016` | `beco()` L728–758 | P1 | 4 / S |
| C-07 | Rua → estreitar visualmente, sujar asfalto, apagar verde-menta | `sug_0055`, `sug_0059` | `ground()` (L187) | P1 | 4 / M |
| C-08 | Carros → caminhão, moto legível, estacionamento irregular, idades | `sug_0059`, `sug_0055` | `street_props` L1370–1379 | P1 | 4 / M |
| C-09 | Bar → envelhecer placa, adicionar tralha, escurecer interior | `sug_0055` | `street_props`, `bar_set` | P1 | 3 / S |
| C-10 | Praça → fonte como foco, quadra no canto, piso com faixa | `osx_0009` | `plaza()` (L1613) | P1 | 4 / M |
| C-11 | Cristo → afastar, escurecer, morro urbanizado, névoa | `osx_0007` | `backdrop` L2330–2343, `props.christ` (L1043) | P1 | 4 / M–L |
| C-12 | Morro → quebrar terraços, variar patamares, cobrir de vegetação | `osx_0007` | `morro()` (L1753) | P0 | 5 / L |
| C-13 | Fundo → variar alturas, recuos, rotações, vazios, zinco | `osx_0007`, `osx_0016` | `background_district` (L1951), `background_house` (L603) | P1 | 4 / M |
| C-14 | Paleta → dessaturar pastéis, mais terra/tijolo/concreto | `aerial` vs `osx_0007`/`sug_0059` | `housegen.PAINTS` (L37), `morro` mats (L1756), `core.init_materials` (L119) | P1 | 4 / S–M |
| C-15 | Céu/luz → menos rosa, nuvens em camadas, haze, sombra suave | `sug_0059`, `osx_0009` | `setup_world()` (L2445) | P2 | 3 / M |
| C-16 | Mirante → parapeito contínuo, vista, banco, moldura vegetal | `sug_0043` | `terraces` (L623), `render_views` | P1 | 3 / M |
| C-17 | Placas → envelhecer, reduzir, mover para a rua | `sug_0055`, `osx_0019` | `props.sign` (L594) | P2 | 2 / S |
| C-18 | Materiais/decals → bordas irregulares, roughness, alpha | `sug_0055`, `osx_0016` | `core.material` (L49), `make_surfaces.py` | P2 | 3 / M |
| C-19 | Casas → 2–3 andares, adições irregulares, menos “caixa” | `sug_0059`, `osx_0007` | `housegen.build_house` | P2 | 3 / M |
| C-20 | Água da fonte → esverdeada/suja, musgo na bacia | `osx_0009` | `props.fountain` | P2 | 2 / S |

---

## 6. Plano por rodadas

### R0 — Baseline e câmeras de comparação (0,5 dia)

- Congelar o snapshot atual; medir beco, rua e praça em planta.
- Criar 6 câmeras de comparação com os enquadramentos de `sug_0037`, `sug_0055`, `sug_0059`, `osx_0007`, `osx_0009` e `osx_0016`.
- Gerar side-by-sides antes/depois. Sem essa base, não há como provar melhora.

**Saída:** prancha `comparacao_<data>/` com 6 pares e cotas.

### R1 — Beco e escadaria (1–2 dias) — P0

Itens: **R-01, R-02, R-03, R-04, A-02, A-09, A-10, C-01…C-06**.
Foco: largura/leitura, lances, degraus, corrimão, tijolo, sujeira, remoção de placas.

**Renders de controle:** `beco_down`, `beco_mid`, `beco_up` + 2 câmeras novas no ângulo de `sug_0037`.
**Saída:** escada com 5–7 lances, 2,2–2,8 m de leitura, cano enferrujado, 3+ clusters de entulho, 0 placas comerciais acima de 2 m.

### R2 — Rua, calçada e fios (1–2 dias) — P0/P1

Itens: **A-01, A-03, A-04, A-05, A-08, A-14, C-07, C-08, C-09, C-15 (parcial)**.
Foco: fiação, caminhão/moto, pneus, calçada portuguesa, sujeira, bar.

**Renders de controle:** `street_wide`, `street_bar`, + 1 câmera baixa no ângulo de `sug_0059`.
**Saída:** 4+ fios por poste, 1 caminhão + 1 moto + 2 carros irregulares, 3+ pilhas de pneus, 1 trecho de calçada portuguesa, meio-fio gasto.

### R3 — Morro, fundo e Cristo (2–3 dias) — P0/P1

Itens: **R-06, A-06, A-07, A-11, C-11, C-12, C-13, C-14, C-19**.
Foco: quebrar terraços, urbanizar o morro do Cristo, variar o fundo, dessaturar.

**Renders de controle:** `aerial`, `mirante_cristo`, + 1 vista do mirante para o núcleo.
**Saída:** nenhum terraço contínuo >8 m; 60% das faces com vegetação; 20% térreas; 20–30% zinco; Cristo ≤8% da altura do quadro e sobre morro escuro/urbanizado.

### R4 — Praça, mirante e vegetação (1–2 dias) — P1

Itens: **R-05, A-12, A-13, C-10, C-16, C-20**.
Foco: fonte de 3 níveis, quadra no canto, parapeito, banco, palmeiras, piso.

**Renders de controle:** `plaza`, `mirante`, + close da fonte.
**Saída:** fonte ≥2,5 m de raio e 3 níveis como foco; quadra ≤40% da praça; 6 bancos; 3 palmeiras; parapeito contínuo de 1,05 m.

### R5 — Polimento e QA visual (1 dia) — P2

Itens: **R-07, R-08, R-09, A-15, C-15, C-17, C-18**.
Foco: céu, decals, placas, “vida” sem NPC, lado a lado final.

**Renders de controle:** as 7 vistas + 6 crops de comparação.
**Saída:** céu com 2–3 camadas, sem rosa uniforme; nenhum decal retangular óbvio; placas gastas; 3 side-by-sides aprovados.

### R6 — Valão (opcional, P3)

Só depois de R1–R4 e com validação de layout. Se entrar: canal de concreto, água barrenta esverdeada, margens com mato/entulho e uma passarela simples. **Não é bloqueador** e não há prova direta nos vídeos principais.

---

## 7. Critérios de aceitação

- [ ] **Beco:** 2,2–2,8 m de leitura; ≥2 mudanças de direção; ≥5 lances; 0 placas comerciais acima de 2 m.
- [ ] **Escada:** concreto cru; ≥3 variações de degrau; nariz gasto; 1 corrimão de cano enferrujado por lance.
- [ ] **Beco:** ≥3 clusters de entulho; ≥2 manchas de umidade por parede; ≥1 lona/tarp.
- [ ] **Rua:** ≥1 caminhão, ≥1 moto, ≥2 carros irregulares; ≥3 pilhas de pneus; ≥1 trecho de calçada portuguesa.
- [ ] **Fios:** ≥4 linhas por poste; ≥2 drops por casa; ≥1 transformador visível por quadra.
- [ ] **Topo:** ≥50% das lajes com 1+ item; ≥20% com prato/varal; ≥20% com zinco.
- [ ] **Morro:** nenhum terraço contínuo >8 m; ≥60% da face com vegetação; ≥20% de casas térreas.
- [ ] **Cristo:** ≤8% da altura do quadro no mirante; morro escuro/urbanizado; névoa.
- [ ] **Praça:** fonte ≥2,5 m de raio, 3 níveis; quadra ≤40% da área; ≥6 bancos; 3 palmeiras.
- [ ] **Céu:** ≥2 camadas de nuvens; rosa dessaturado; névoa a 100 m.
- [ ] **Paleta:** ≥60% terra/tijolo/concreto no aéreo; pastéis dessaturados.
- [ ] **Performance:** +≤10% de tris; LODs para props de fundo; meta de 60 FPS mantida (critério da E).
- [ ] **Nenhum NPC adicionado:** a vida vem de objetos, marcas e iluminação.

---

## 8. O que NÃO fazer

1. **Não alargar a rua.** A referência é estreita; o problema é a limpeza, não a falta de espaço.
2. **Não copiar o litoral.** `sug_0033` é a orla, outra área do mapa; o nosso núcleo é favela encosta.
3. **Não transformar chuva em clima permanente.** `osx` é referência de material molhado; a Bíblia pede golden hour sem chuva.
4. **Não encher de NPCs.** A referência é multiplayer; a ausência de gente não é defeito. Vida = objetos e uso.
5. **Não cobrir tudo de grafite.** A referência tem tags esparsas + 1 mural grande; grafite em cada parede vira parque temático.
6. **Não trocar todas as lajes por zinco.** A referência tem os dois; manter 70–80% de laje e 20–30% de zinco no fundo.
7. **Não estreitar o beco abaixo de 2,2 m jogáveis.** A leitura de aperto vem de projeções, curvas e um beco secundário.
8. **Não adicionar valão sem confirmação.** Não há prova clara nos vídeos principais; é P3.
9. **Não aumentar o Cristo.** O problema é distância/contexto, não tamanho; aumentar piora.
10. **Não usar texturas de outra favela sem ajuste.** `mosaic_wave` é calçada; `concrete_form` é forma de concreto, não tijolo.

---

## 9. Apêndice A — frames usados como evidência

| Frame | t≈ | O que prova | Uso |
|---|---:|---|---|
| `sug_0031.jpg` | 240 s | Estrada de terra vermelha, encosta verde, mar | Terra vermelha (apoio) |
| `sug_0033.jpg` | 256 s | Calçada portuguesa em ondas, orla, cerca azul, caminhão-tanque | Calçada, contexto |
| `sug_0037.jpg` | 288 s | Escada estreita, cano enferrujado, concreto cru, jogador | Beco/escada |
| `sug_0043.jpg` | 336 s | Mirante, parapeito, portão, palmeira, prédios altos | Mirante |
| `sug_0049.jpg` | 384 s | Prédios altos, rua, cartazes, grafite | Contexto urbano |
| `sug_0055.jpg` | 432 s | Rua, carros encostados, calçada, muro amarelo, serra | Rua/carros |
| `sug_0059.jpg` | 464 s | Fios, lona, caminhão, pneus, casas no morro, nuvens | Fios/topo/silhueta |
| `osx_0007.jpg` | 72 s | Cristo distante sobre morro denso, mato alto | Cristo/morro |
| `osx_0008.jpg` | 84 s | Viela azul estreita, porta enferrujada, cerca ondulada, mato | Largura/materiais |
| `osx_0009.jpg` | 96 s | Fonte de 3 níveis, prédio verde, piso com faixa verde | Praça/fonte |
| `osx_0016.jpg` | 180 s | Laje de tijolo molhada, parapeito, zinco, pratos | Laje/topo |
| `osx_0019.jpg` | 216 s | Muros altos, mural, laje, viela | Grafite/escala |
| `dxd_0010.jpg` | 810 s | Água barrenta, vegetação | Valão (apoio, não prova) |
| `gp4_0002.jpg` | 90 s | Estrada de terra vermelha, muro, mata | Terra vermelha (apoio) |
| `gp4_0003.jpg` | 180 s | Ladeira, contenção, vegetação densa | Terra/vegetação (apoio) |

## 10. Apêndice B — prints atuais

| Print | O que olhar | Status |
|---|---|---|
| `aerial.png` | Terraços, fileiras, paleta, topo, Cristo fora de quadro | Reprova silhueta/fundo |
| `beco_up.png` | Placas, piso, corrimão, largura | Reprova |
| `beco_mid.png` | Ponte, lances, materiais | Parcial |
| `beco_down.png` | Eixo, portas, piso, luz | Parcial |
| `street_wide.png` | Asfalto, carros, fios, calçada | Parcial |
| `street_bar.png` | Bar, placa, tralha, desgaste | Parcial |
| `plaza.png` | Quadra vs fonte, gols, piso | Reprova |
| `mirante.png` | Vista, parapeito, quiosque | Reprova |
| `mirante_cristo.png` | Escala/distância do Cristo, morro | Reprova |
| `_all_sheet.png` | Conjunto | Referência de leitura |

---

## 11. Fechamento

**Se só uma rodada for possível:** R1 (beco) + **A-01** (fios). São as duas maiores quebras de imersão por custo. O beco é a vista que o jogador mais associa a “favela”; os fios são o detalhe que mais aparece em qualquer enquadramento de rua.

**Se duas rodadas:** R1 + R2. A rua suja e com caminhão/moto/pneus muda o aéreo e o primeiro plano sem tocar na estrutura.

**Se três rodadas:** R1 + R2 + R3. Aí a silhueta (morro/Cristo/fundo) deixa de parecer fortaleza e o mapa passa de “cenográfico” para “favela”.

**Ordem de maior retorno:** R1 → A-01 → R2 → C-12/C-11 → R4 → R5.

**O que este relatório não fez:** não alterou código, assets, `.blend`, colisores, spawns ou o mapa; não reavaliou interiores, performance ou jogabilidade. As propostas de arquivo/função são hipóteses de implementação, não mudanças aplicadas.

---

*Auditoria de arte comparativa — 06/12/2026. Evidências em `renders/favela/video_ref/` e `renders/favela/views_G/`.*
