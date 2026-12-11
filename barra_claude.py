"""Monta a barra do Claude Code com os campos nativos que ele envia ao statusLine."""

import json
from pathlib import Path
import subprocess
import sys


def campo(dados, *chaves):
    for chave in chaves:
        if not isinstance(dados, dict):
            return None
        dados = dados.get(chave)
    return dados


def numero(valor):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return round(valor)


def ramo_git(pasta):
    if not pasta:
        return None
    try:
        saida = subprocess.run(
            ["git", "-C", pasta, "branch", "--show-current"],
            capture_output=True, text=True, timeout=1,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return saida.stdout.strip() or None


def montar(dados):
    if not isinstance(dados, dict):
        dados = {}
    pasta = campo(dados, "workspace", "project_dir") or campo(dados, "workspace", "current_dir") \
        or dados.get("cwd")
    partes = []
    if isinstance(pasta, str) and pasta:
        partes.append(Path(pasta).name or pasta)
        ramo = ramo_git(pasta)
        if ramo:
            partes.append(ramo)

    modelo = campo(dados, "model", "display_name") or campo(dados, "model", "id")
    esforco = campo(dados, "effort", "level")
    if isinstance(modelo, str) and modelo:
        partes.append(f"{modelo} {esforco}" if isinstance(esforco, str) and esforco else modelo)

    livre = numero(campo(dados, "context_window", "remaining_percentage"))
    if livre is None:
        usado = numero(campo(dados, "context_window", "used_percentage"))
        livre = None if usado is None else 100 - usado
    if livre is not None:
        # Desde a 2.1.336 a base é o ponto de auto-compactação, não a janela do modelo
        # (com a auto-compactação desligada, volta a ser a janela inteira).
        partes.append(f"contexto {livre}% livre até compactar")

    for rotulo, chave in (("5h", "five_hour"), ("semana", "seven_day")):
        uso = numero(campo(dados, "rate_limits", chave, "used_percentage"))
        if uso is not None:
            partes.append(f"{rotulo} {uso}%")

    return " · ".join(partes) or "Claude"


def main():
    try:
        dados = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        dados = {}
    print(montar(dados))


if __name__ == "__main__":
    main()
