"""Atualiza os documentos de passagem com o estado da revisao D."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def write(name, text):
    data = text.replace("\n", "\r\n")
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="") as f:
        f.write(data)
    print("ok", name, len(data.encode("utf-8")))


# ---- PROGRESSO
s = read("PROGRESSO.md")
s = s.replace(
    "Última atualização: 13/11/2026 (mapa **FAVELA** e o competitivo virou **MODO FAVELA**: Polícia contra Bandido).",
    "Última atualização: 05/12/2026 (mapa **FAVELA** novo em revisão D, ainda não publicado).")
if "## 05/12 — Mapa FAVELA novo, revisão D" not in s:
    s += """
## 05/12 — Mapa FAVELA novo, revisão D (não publicado)
- Quarteirão **200 × 155 m**: beco de 3,2 m com 3 lances, praça com fonte, mirante, morro de 7 patamares e platô com capela.
- **15 casas** (10 entráveis, 2 lojas), 136 cômodos, 68 portas, 251 janelas; paredes 0,18/0,12 m, colunas 0,20 m, vigas, lajes e telhados.
- **8 veículos reais CC-BY** (Uno, Kombi, Fusca, Chevette, CB750) e 6 cadeiras monobloc CC0; créditos em `docs/favela/CREDITOS-MODELOS.md`.
- Orçamento: GLB **38,4 MB**, **319.720 tris**, **91 draw calls**, 91 materiais, 193 nós; QA **29 PASS / 0 WARN / 0 FAIL**.
- Atlas único de decalques (30 → 1 material), tapetes reais, céu sem emenda, serras suaves, remendos de reboco, portas abrindo para fora.
- Evidências: 14 renders 1600×900 em `renders/favela/views/`, snapshot congelado em `renders/favela/critique_C2/`, 4 capturas do jogo.
- Teste no navegador: MODO FAVELA 5v5, 60 FPS, spawn (-12, 8.94, -21), escada do beco y 0→2,94, bar, tiro 30→25.
- Parecer: `docs/favela/CRITICA-2026-12-05-D.md`.
- Push bloqueado: a conta `gh` não tem permissão em `midasgolias-commits/SHADOW-OPS`.
"""
write("PROGRESSO.md", s)

# ---- CONTINUAR
s = read("CONTINUAR.md")
s = s.replace(
    "Atualizado em 13/11/2026 (mapa FAVELA removido; MODO FAVELA continua nos outros mapas).",
    "Atualizado em 05/12/2026 (mapa FAVELA novo em revisão D, não publicado).")
anchor = "# SHADOW OPS: guia para continuar em outra conversa\n"
if "FAVELA revisão D (não publicada)" not in s:
    s = s.replace(anchor, anchor + """
> **05/12/2026 — FAVELA revisão D (não publicada):** quarteirão 200 × 155 m, 15 casas (10 entráveis), 136 cômodos, 8 veículos reais CC-BY, 6 cadeiras CC0. GLB 38,4 MB, **319.720 tris / 91 draw calls**, QA **29 PASS / 0 WARN / 0 FAIL**. Evidências em `renders/favela/critique_C2/`; parecer em `docs/favela/CRITICA-2026-12-05-D.md`. Teste no navegador: MODO FAVELA 5v5, 60 FPS, escada do beco e tiro 30→25.
""", 1)
write("CONTINUAR.md", s)

# ---- PROXIMA-SESSAO
s = read("PROXIMA-SESSAO.md")
s = s.replace("# PRÓXIMA SESSÃO — leia isto primeiro (atualizado 26/11/2026)",
              "# PRÓXIMA SESSÃO — leia isto primeiro (atualizado 05/12/2026)")
anchor = "Depois deste, leia `CONTINUAR.md` (visão técnica) e o fim de `PROGRESSO.md` (histórico detalhado).\n"
if "estado novo" not in s:
    s = s.replace(anchor, anchor + """
> **05/12/2026 — estado novo:** o mapa FAVELA foi refeito do zero e está na revisão D (não publicado). Quarteirão 200 × 155 m, 15 casas (10 entráveis, 2 lojas), 136 cômodos, beco de 3,2 m, praça, mirante, morro de 7 patamares e platô. GLB 38,4 MB, **319.720 tris / 91 draw calls**, QA **29 PASS / 0 WARN / 0 FAIL**. Evidências em `renders/favela/critique_C2/`; parecer em `docs/favela/CRITICA-2026-12-05-D.md`. A seção 4 abaixo é o histórico da primeira tentativa (reprovada); o estado novo é este.
""", 1)
write("PROXIMA-SESSAO.md", s)
