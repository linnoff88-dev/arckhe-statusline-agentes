"""Instala os avisos compartilhados e configura as barras do Codex CLI e do Claude Code."""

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


def configurar_barra_claude(original, comando):
    dados = json.loads(original or "{}")
    if not isinstance(dados, dict):
        raise ValueError("O settings.json do Claude precisa ser um objeto JSON.")
    if "statusLine" in dados:
        return original
    dados["statusLine"] = {"type": "command", "command": comando}
    return json.dumps(dados, ensure_ascii=False, indent=2) + "\n"


SKILL = Path(__file__).resolve().with_name("skills") / "session-handoff"


def ligar_skill(pasta):
    """Liga a skill session-handoff do kit em uma pasta de skills; mantém outra que já exista."""
    destino = pasta / SKILL.name
    if destino.is_symlink() and destino.resolve() == SKILL:
        return f"Skill session-handoff conferida em {pasta}"
    if destino.exists() or destino.is_symlink():
        return f"Skill session-handoff mantida: {destino} já existe"
    pasta.mkdir(parents=True, exist_ok=True)
    destino.symlink_to(SKILL)
    return f"Skill session-handoff instalada em {pasta}"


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


def instalar(perfil, regra, migrar, claude=None, skills_codex=None, skill_claude=True):
    if not regra.is_file():
        raise ValueError(f"Arquivo de regras ausente: {regra}")
    if claude is not None:
        barra = claude / "statusline-agentes.py"
        codigo_barra = Path(__file__).resolve().with_name("barra_claude.py")
        if (barra.exists() or barra.is_symlink()) and not (
            barra.is_symlink() and barra.resolve() == codigo_barra
        ):
            raise ValueError(f"Já existe uma instalação diferente em {barra}.")
        settings = claude / "settings.json"
        settings_atual = settings.read_text() if settings.exists() else ""
        settings_novo = configurar_barra_claude(
            settings_atual, shlex.join(["python3", str(barra)]),
        )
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

    if claude is not None:
        if settings_novo == settings_atual and not barra.is_symlink():
            print(f"Barra do Claude mantida: {settings} já define statusLine")
        else:
            claude.mkdir(parents=True, exist_ok=True)
            if not barra.is_symlink():
                barra.symlink_to(codigo_barra)
            gravar_config(settings, settings_atual, settings_novo)
            print(f"Barra do Claude conferida em {claude}")
        if skill_claude:
            print(ligar_skill(claude / "skills"))

    if skills_codex is not None:
        print(ligar_skill(skills_codex))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    parser.add_argument(
        "--claude-home", type=Path,
        default=Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"),
    )
    parser.add_argument(
        "--sem-claude", action="store_true",
        help="Configura só o Codex e não mexe na barra do Claude.",
    )
    parser.add_argument(
        "--skills-codex", type=Path, default=Path.home() / ".agents/skills",
        help="Pasta de skills do Codex que recebe a session-handoff.",
    )
    parser.add_argument(
        "--sem-skill", action="store_true",
        help="Não instala a skill session-handoff.",
    )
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
            None if argumentos.sem_claude else argumentos.claude_home.expanduser().resolve(),
            None if argumentos.sem_skill else argumentos.skills_codex.expanduser().resolve(),
            skill_claude=not argumentos.sem_skill,
        )
    except (OSError, ValueError) as erro:
        parser.exit(1, f"{erro}\n")
