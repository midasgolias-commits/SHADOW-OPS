"""Conserta o texto de evidencias quebrado no PROGRESSO.md."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
P = os.path.join(ROOT, "PROGRESSO.md")
BT = chr(96)  # backtick

s = open(P, encoding="utf-8", newline="").read()

bad = ("em enders/favela/views/\\, snapshot congelado em "
       "enders/favela/critique_C2/\\, 4 capturas do jogo.")
good = ("em " + BT + "renders/favela/views/" + BT + ", snapshot congelado em "
        + BT + "renders/favela/critique_C2/" + BT + ", 4 capturas do jogo.")

print("achou variante quebrada:", bad in s)
s = s.replace(bad, good)

# qualquer sobra de "enders/" vira "renders/"
s = s.replace("`enders/", BT + "renders/")
s = s.replace(" enders/", " renders/")
s = s.replace("\\,", ",")

open(P, "w", encoding="utf-8", newline="").write(s)

i = s.find("Evid")
print(repr(s[i:i + 230]))
left = [ln for ln in s.split("\n") if ln.startswith("enders") or "\\," in ln]
print("linhas restantes com problema:", left)
