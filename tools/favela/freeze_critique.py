"""Congela a evidência de uma revisão para o crítico, sem apagar a pasta.

Uso:
  python tools/favela/freeze_critique.py --rev E \
      --views renders/favela/views_E2 --snap renders/favela/critique_E

Copia renders, folha de contato, JSONs de auditoria/QA, GLB e o código-fonte
que gera o mapa. Também escreve MANIFEST.json com tamanhos e hashes.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "assets", "maps", "favela")

JSONS = ["audit.json", "qa.json", "houses_test.json", "stats_test.json",
         "colliders_test.json"]
# provas de jogo da revisão J (pasta própria; nada de arquivo velho misturado)
EVIDENCE = ["anim_J", "chars_J", "throw_J", "throw_urban_J", "grenade_J", "orbit_J",
            "feedback_J"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", required=True)
    ap.add_argument("--views", required=True)
    ap.add_argument("--snap", required=True)
    args = ap.parse_args()
    views = os.path.abspath(args.views)
    snap = os.path.abspath(args.snap)
    os.makedirs(snap, exist_ok=True)
    files = {}

    # renders oficiais + folha de contato
    for name in sorted(os.listdir(views)):
        if not name.endswith(".png"):
            continue
        src = os.path.join(views, name)
        dst = os.path.join(snap, name)
        shutil.copy2(src, dst)
        files[name] = {"bytes": os.path.getsize(dst), "sha256": sha(dst)}

    # JSONs de auditoria/QA e GLB
    for name in JSONS:
        src = os.path.join(DATA, name)
        if os.path.exists(src):
            dst = os.path.join(snap, name)
            shutil.copy2(src, dst)
            files[name] = {"bytes": os.path.getsize(dst), "sha256": sha(dst)}
    glb = os.path.join(DATA, "favela_test.glb")
    dst = os.path.join(snap, "favela_test.glb")
    shutil.copy2(glb, dst)
    files["favela_test.glb"] = {"bytes": os.path.getsize(dst), "sha256": sha(dst)}

    # fonte que gera o mapa
    src_dir = os.path.join(snap, "source")
    os.makedirs(os.path.join(src_dir, "tools", "favela"), exist_ok=True)
    for name in sorted(os.listdir(os.path.join(ROOT, "tools", "favela"))):
        if name.endswith(".py"):
            shutil.copy2(os.path.join(ROOT, "tools", "favela", name),
                         os.path.join(src_dir, "tools", "favela", name))
    shutil.copy2(os.path.join(ROOT, "tools", "favela_textures.py"),
                 os.path.join(src_dir, "tools", "favela_textures.py"))
    os.makedirs(os.path.join(src_dir, "docs", "favela"), exist_ok=True)
    for name in sorted(os.listdir(os.path.join(ROOT, "docs", "favela"))):
        if name.endswith(".md"):
            shutil.copy2(os.path.join(ROOT, "docs", "favela", name),
                         os.path.join(src_dir, "docs", "favela", name))
    shutil.copy2(os.path.join(ROOT, "src", "world", "FavelaData.js"),
                 os.path.join(src_dir, "FavelaData.js"))
    # código de jogo exercitado pelas evidências (hitmarker, recuo, faca,
    # câmera, granada): antes o snapshot não permitia conferir essas correções
    game_files = [
        "index.html", "src/styles/main.css",
        "src/core/Game.js", "src/core/Assets.js", "src/main.js",
        "src/player/PlayerController.js", "src/player/CharacterAnimator.js",
        "src/player/KnifeSlash.js", "src/player/FirstPersonView.js",
        "src/weapons/WeaponSystem.js", "src/weapons/WeaponModels.js",
        "src/weapons/Weapons.js", "src/weapons/Effects.js",
        "src/weapons/Grenades.js", "src/weapons/Grips.js",
        "src/weapons/MuzzleFlash.js", "src/world/MapData.js",
        "assets/config/grips.json", "version.json",
    ]
    for rel in game_files:
        src = os.path.join(ROOT, rel)
        dst = os.path.join(src_dir, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    # scripts CDP que geraram as provas de jogo (reprodutibilidade)
    os.makedirs(os.path.join(src_dir, "tools", "cdp"), exist_ok=True)
    for name in ("cdp_anim.mjs", "cdp_anim_fix.mjs", "cdp_chars.mjs", "cdp_throw.mjs",
                 "cdp_grenade.mjs", "cdp_feedback.mjs", "cdp_orbit.mjs",
                 "cdp_knife_probe.mjs", "cdp_eval.mjs", "cdp_favela.mjs",
                 "run_j_evidence.ps1", "run_anim_fix.ps1", "run_urban_fix.ps1",
                 "run_j_fix2.ps1"):
        src = os.path.join(ROOT, "tools", name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(src_dir, "tools", "cdp", name))

    # provas de jogo (animações, granada, arremesso, órbita, feedback)
    for name in EVIDENCE:
        src = os.path.join(ROOT, "renders", "favela", name)
        if not os.path.isdir(src):
            continue
        for base, _dirs, names in os.walk(src):
            rel_dir = os.path.relpath(base, os.path.join(ROOT, "renders", "favela"))
            dst_dir = os.path.join(snap, "evidence", rel_dir)
            os.makedirs(dst_dir, exist_ok=True)
            for fn in sorted(names):
                dst_file = os.path.join(dst_dir, fn)
                shutil.copy2(os.path.join(base, fn), dst_file)
                rel = os.path.relpath(dst_file, snap).replace("\\", "/")
                files[rel] = {"bytes": os.path.getsize(dst_file),
                              "sha256": sha(dst_file)}
    # H-22: o source copiado também entra no MANIFEST (antes eram 31 arquivos
    # indexados e 33 no diretório; o revisor não conseguia conferir o hash).
    for base, _dirs, names in os.walk(src_dir):
        for name in sorted(names):
            p = os.path.join(base, name)
            rel = os.path.relpath(p, snap).replace("\\", "/")
            files[rel] = {"bytes": os.path.getsize(p), "sha256": sha(p)}

    with open(os.path.join(DATA, "audit.json"), encoding="utf-8") as f:
        audit = json.load(f)
    with open(os.path.join(DATA, "qa.json"), encoding="utf-8") as f:
        qa = json.load(f)
    # I-01: prova de que o GLB servido pelo jogo (assets/maps/favela.glb, o
    # caminho de MapData.js) e byte a byte o mesmo do snapshot.
    served = os.path.join(ROOT, "assets", "maps", "favela.glb")
    snap_glb = files["favela_test.glb"]
    served_info = {"path": "assets/maps/favela.glb",
                   "bytes": os.path.getsize(served), "sha256": sha(served)}
    served_info["matches_snapshot"] = (served_info["sha256"] == snap_glb["sha256"]
                                       and served_info["bytes"] == snap_glb["bytes"])
    if not served_info["matches_snapshot"]:
        print("AVISO: assets/maps/favela.glb NAO bate com favela_test.glb do snapshot")
    manifest = {
        "revisao": args.rev,
        "gerado_em": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "views": os.path.relpath(views, ROOT).replace("\\", "/"),
        "glb": audit.get("glb"),
        "served_glb": served_info,
        "qa": {"result": qa.get("result"),
               "pass": len(qa.get("pass", [])),
               "warn": len(qa.get("warn", [])),
               "fail": len(qa.get("fail", []))},
        "files": files,
    }
    with open(os.path.join(snap, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("ok", snap, len(files), "arquivos indexados")


if __name__ == "__main__":
    main()
