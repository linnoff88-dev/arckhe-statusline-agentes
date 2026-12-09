"""Instala os avisos compartilhados e configura a barra do Codex CLI."""

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import tempfile
import tomllib


CAMPOS = [
    "project-name", "git-branch", "model-with-reasoning",
    "context-remaining", "five-hour-limit", "weekly-limit",
]


def configurar_barra(original):
    config = tomllib.loads(original)
    tui = config.setdefault("tui", {})
    if "status_line" in tui:
        return original
    tui["status_line"] = CAMPOS
    linha = "status_line = " + json.dumps(CAMPOS)
    chave = r"""(?:tui|"tui"|'tui')"""
    candidatos = []
    for secao in re.finditer(rf"^[ \t]*\[[ \t]*{chave}[ \t]*\][ \t]*(?:#.*)?$", original, re.M):
        fim = secao.end()
        candidatos.append(original[:fim] + "\n" + linha + "\n" + original[fim:].removeprefix("\n"))
    for inline in re.finditer(rf"^[ \t]*{chave}[ \t]*=[ \t]*\{{([^\n]*)", original, re.M):
        inicio = inline.start(1)
        for fechamento in re.finditer(r"\}(?=[ \t]*(?:#.*)?$)", inline[1]):
            fim = inicio + fechamento.start()
            campos = original[inicio:fim].rstrip()
            convertido = campos + (", " if campos else "") + linha + " "
            candidatos.append(original[:inicio] + convertido + original[fim:])
    candidatos.append(original + "\n[tui]\n" + linha + "\n")
    candidatos.append("tui." + linha + "\n" + original)
    for resultado in candidatos:
        try:
            if tomllib.loads(resultado) == config:
                return resultado
        except tomllib.TOMLDecodeError:
            continue
    raise ValueError("O formato da seção TUI não pôde ser preservado.")


def atualizar_json(original, comando):
    dados = json.loads(original or "{}")
    grupos = dados.setdefault("hooks", {}).setdefault("SessionStart", [])
    matcher = "startup|resume|clear|compact"
    instalados = [
        (grupo, hook)
        for grupo in grupos for hook in grupo["hooks"]
        if hook.get("command") == comando
    ]
    if len(instalados) == 1 and instalados[0][0].get("matcher") in (None, matcher):
        return original
    if instalados:
        handler = instalados[0][1]
        for grupo, hook in instalados:
            grupo["hooks"].remove(hook)
        grupos[:] = [grupo for grupo in grupos if grupo["hooks"]]
    else:
        handler = {
            "type": "command",
            "command": comando,
            "timeout": 5,
            "statusMessage": "Carregando avisos do terminal",
        }
    grupos.append({"matcher": matcher, "hooks": [handler]})
    return json.dumps(dados, ensure_ascii=False, indent=2) + "\n"


def gravar_config(caminho, original, atualizado):
    if atualizado == original:
        return
    destino = caminho.resolve()
    if destino.exists():
        backup = destino.with_name(destino.name + ".antes-statusline")
        if not backup.exists():
            shutil.copy2(destino, backup)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=destino.parent, delete=False,
    ) as temporario:
        temporario.write(atualizado)
    arquivo = Path(temporario.name)
    try:
        if destino.exists():
            shutil.copymode(destino, arquivo)
        arquivo.replace(destino)
    finally:
        arquivo.unlink(missing_ok=True)


def instalar(perfil, regra, migrar):
    if not regra.is_file():
        raise ValueError(f"Arquivo de regras ausente: {regra}")
    hooks = perfil / "hooks.json"
    pasta_hooks = hooks.resolve().parent / "hooks"
    executavel = pasta_hooks / "avisos-terminal.py"
    regra_local = executavel.with_suffix(".md")
    codigo = Path(__file__).resolve().with_name("avisos_terminal.py")
    migracao_antiga = (
        migrar and executavel.is_file() and not executavel.is_symlink()
        and executavel.read_text().startswith('"""Carrega a regra de avisos compartilhada')
    )
    for link, alvo in ((executavel, codigo), (regra_local, regra)):
        if link.is_symlink() and link.resolve() == alvo:
            continue
        if (link.exists() or link.is_symlink()) and not (link == executavel and migracao_antiga):
            raise ValueError(f"Já existe uma instalação diferente em {link}.")

    config = perfil / "config.toml"
    config_atual = config.read_text() if config.exists() else ""
    hooks_atuais = hooks.read_text() if hooks.exists() else ""
    config_novo = configurar_barra(config_atual)
    comando = shlex.join(["python3", str(executavel)])
    hooks_novos = atualizar_json(hooks_atuais, comando)

    pasta_hooks.mkdir(parents=True, exist_ok=True)
    if not regra_local.is_symlink():
        regra_local.symlink_to(regra)
    if migracao_antiga:
        backup = executavel.with_suffix(".py.antes-statusline")
        if not backup.exists():
            shutil.copy2(executavel, backup)
        with tempfile.TemporaryDirectory(dir=pasta_hooks) as pasta:
            link = Path(pasta) / executavel.name
            link.symlink_to(codigo)
            os.replace(link, executavel)
    elif not executavel.is_symlink():
        executavel.symlink_to(codigo)

    gravar_config(config, config_atual, config_novo)
    gravar_config(hooks, hooks_atuais, hooks_novos)
    print(f"Instalação conferida em {perfil}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    parser.add_argument(
        "--regra", type=Path,
        default=Path.home() / "projetos/execucao-longa/regras/avisos-terminal.md",
    )
    parser.add_argument(
        "--migrar-hook-local", action="store_true",
        help="Substitui a cópia do hook do protótipo por um link, com backup.",
    )
    argumentos = parser.parse_args()
    try:
        instalar(
            argumentos.codex_home.expanduser().resolve(),
            argumentos.regra.expanduser().resolve(),
            argumentos.migrar_hook_local,
        )
    except (OSError, ValueError) as erro:
        parser.exit(1, f"{erro}\n")
