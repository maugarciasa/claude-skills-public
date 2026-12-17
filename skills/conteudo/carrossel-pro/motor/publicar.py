#!/usr/bin/env python3
"""Sobe as lâminas do carrossel para o Google Drive (rclone, remoto gdrive:), gera um link por arquivo
e grava postagem.json na pasta do carrossel. NÃO agenda nem publica: quem agenda é o Metricool,
só depois do "autorizo" do usuário.

uso: publicar.py <pasta-do-carrossel> [--quando 2026-11-12T07:00]
"""
import argparse, glob, json, os, shutil, subprocess, sys
from pathlib import Path

DESTINO = "gdrive:Nallon/Carrosseis"


def rclone():
    exe = shutil.which("rclone")
    if exe:
        return exe
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    achados = sorted(glob.glob(str(base / "Rclone.Rclone*" / "**" / "rclone.exe"), recursive=True))
    if achados:
        return achados[0]
    sys.exit("ERRO: rclone não encontrado (winget install Rclone.Rclone)")


def roda(*args):
    r = subprocess.run([RC, *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"ERRO rclone {' '.join(args[:2])}: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--quando", help="data e hora local, ex.: 2026-11-12T07:00")
a = ap.parse_args()
pasta = Path(a.pasta).resolve()
ent = pasta / "entrega"
videos = sorted(p for p in ent.glob("[0-9][0-9]_*.*") if p.suffix.lower() in (".mp4", ".png", ".jpg"))
leg = ent / "legenda.txt"
if not videos or not leg.exists():
    sys.exit(f"ERRO: faltam lâminas ou legenda.txt em {ent} (rode o render antes)")

RC = rclone()
nome = pasta.name
destino = f"{DESTINO}/{nome}"
roda("copy", str(ent), destino, "--include", "[0-9][0-9]_*", "--include", "legenda.txt")
links = []
for v in videos:
    link = roda("link", f"{destino}/{v.name}")
    links.append({"arquivo": v.name, "link": link})
    print(f"  {v.name}  {link}")

post = {
    "carrossel": nome,
    "rede": "instagram",
    "tipo": "POST",
    "quando": a.quando,
    "fuso": "America/Sao_Paulo",
    "legenda": leg.read_text(encoding="utf-8").strip(),
    "midia": [x["link"] for x in links],
    "arquivos": links,
    "pasta_drive": destino,
    "autorizado": False,
}
(pasta / "postagem.json").write_text(json.dumps(post, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"salvo: {pasta / 'postagem.json'}  ({len(links)} lâminas, autorizado=false)")
