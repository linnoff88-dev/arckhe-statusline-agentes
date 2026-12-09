"""Carrega a regra de avisos compartilhada nas sessões interativas do Codex."""

import json
import os
from pathlib import Path
import sys


def terminal_interativo():
    try:
        evento = json.load(sys.stdin)
        with open(evento["transcript_path"], encoding="utf-8") as sessao:
            metadados = json.loads(sessao.readline())
        return (
            metadados.get("type") == "session_meta"
            and metadados["payload"].get("originator") == "codex-tui"
        )
    except (OSError, AttributeError, TypeError, KeyError, ValueError):
        return False


def main():
    modo = os.environ.get("LONGRUN_AVISOS")
    if modo == "0" or (modo != "1" and not terminal_interativo()):
        return

    regra = Path(__file__).absolute().with_suffix(".md")
    try:
        contexto = regra.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return

    if contexto:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": contexto,
        }}, ensure_ascii=False))


if __name__ == "__main__":
    main()
