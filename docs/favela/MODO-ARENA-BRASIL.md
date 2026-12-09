# Modo Favela — alinhamento com Arena Brasil / Squad Favela

## Conceito de referência

O **Arena Brasil** é um mod de **Squad** com partidas **PvP** de grande escala
(servidores que chegam a ~95 jogadores). Os modos usados nas referências são
**Invasion** e **RAAS**: times disputam **pontos de captura** no mapa, com
spawns, frentes e objetivo de domínio. Não há modo de bomba/C4 e não há bots
nas partidas oficiais.

Fontes consultadas: <https://arenabrasil.club> e o histórico de servidores no
BattleMetrics (modo Invasion, mapas Trinca Ferro, Favela do Panda, Favela do
Kokao, Vidigal, Complexo do Vale e Sumário).

## O que o mapa entrega

- **Pontos de captura A e B** em piso válido, com zona de 4 × 3 m (A) e
  5 × 3,5 m (B); o antigo conceito de “bombsites” foi abandonado.
- **5 spawns de ataque (Polícia)** na rua de trás e **5 spawns de defesa
  (Bandido)** no terraço/mirante, voltados para os pontos.
- **Zonas de time** e dados de piso em `src/world/FavelaData.js`; o minimapa
  desenha as letras A/B e o jogo usa os pontos como referência de objetivo.
- **Sem C4, sem plantar bomba, sem desarme**: os textos do menu, do seletor de
  lado e da sala falam em “pontos de captura” e “domínio”.
- **Sem bots no conceito do modo**: a descrição oficial do Favela não promete
  bots. O preenchimento automático de vagas com IA continua existindo apenas
  como **ferramenta de teste offline** do protótipo; ao jogar PvP online, as
  vagas são de jogadores reais.

## O que ainda é protótipo de jogo (fora do escopo do mapa)

- O protótipo web não tem servidor de 95 jogadores; a sala atual é 5v5.
- A lógica de progresso de captura (tempo na zona, contagem, tickets) ainda
  não foi implementada. O mapa já entrega os pontos, spawns, zonas e colisão
  necessários para essa lógica.
- Bots de treino e o modo MATA-MATA continuam disponíveis em separado; não
  fazem parte da apresentação oficial do MODO FAVELA.

## Arquivos alterados nesta etapa

- `src/ui/FrontMenu.js`: descrição e fatos do modo.
- `src/ui/Lobby.js`: subtítulo do modo e descrição do agente defensor.
- `src/ui/TeamPicker.js`: descrição dos lados Polícia/Bandido.
- `docs/favela/REFERENCIAS.md` e `docs/favela/CRITERIOS.md`: “sites A/B” virou
  “pontos de captura A/B”.
- `docs/favela/CREDITOS-MODELOS.md`: crédito do Cristo importado.
