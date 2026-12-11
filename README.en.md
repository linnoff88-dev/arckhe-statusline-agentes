# Statusline Agentes

[![Statusline Agentes](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-statusline-agentes/guia/en/)

[PT](README.md) · **EN** · [ES](README.es.md) · [Guide](https://linnoff88-dev.github.io/arckhe-statusline-agentes/guia/en/)

## What it is

See the context and limits of Codex and Claude Code as they work. When you wrap up a task, see what was done, what comes next, what needs your input, and whether you can close the terminal.

Each status bar uses its agent’s native fields. The Codex wrap-up notice reads the same file Claude uses through `hook-longrun`. If Claude already has a status bar configured, the kit keeps it.

## Start with your AI assistant

> Read the Statusline Agentes project, explain what the status bar shows, and check whether I can use the same wrap-up rule in Claude and Codex. Before changing any files, tell me what you plan to change and wait for my approval. Start with a test profile.

---

## Roadmap

1. See the project, model, effort, context, and limits in the Codex and Claude Code status bars.
2. Read the wrap-up notice to see what comes next and whether you need to act.
3. Edit the shared rule and check the format in a new session with each agent.

The [Playbook](PLAYBOOK.md) shows how to install, test, and restore the configuration. The kit is in this repository.

The Playbook is in Portuguese.

## Technical setup

Use Linux, Python 3.11 or later, the Codex CLI, and Claude Code for the second status bar. Choose the same rule file Claude already uses or follow the [playbook](PLAYBOOK.md) to set up the shared rule. From the root of this kit, replace the path with your own.

```bash
python3 instalar.py --regra /caminho/para/avisos-terminal.md
python3 -m unittest discover -s tests -v
```

If Codex prompts you, review the hook with the `/hooks` command. The installer preserves any Codex status bar fields and Claude `statusLine` settings that are already defined. Use `--sem-claude` to configure only Codex.

The kit also includes the `session-handoff` skill in `skills/`. The installer links it in `~/.claude/skills` and `~/.agents/skills` (`--skills-codex` changes the Codex directory). If a skill with that name already exists, it is kept. Use `--sem-skill` to skip installing it.

## The process from start to finish

1. 🧠 Make sure you have Python 3.11+, the Codex CLI, and the rule from the `execucao-longa` repository. If an existing Claude installation loads the rule from a different path, choose one file that both agents can use.
2. 🧠 From the root of this project, run `python3 instalar.py --regra /caminho/para/avisos-terminal.md`. Pass `--codex-home` with the path to your Codex profile directory. The default is `~/.codex`. Pass `--claude-home` with the path to your Claude configuration directory. The default is `CLAUDE_CONFIG_DIR` or `~/.claude`.
3. ⚙️ For Codex, the installer configures the status bar if the profile still uses the defaults and registers a `SessionStart` hook. For Claude, it writes `statusLine` to `settings.json` if no status bar is configured. The links it creates point to the code in this kit and to the shared rule.
4. 🧠 On a fresh installation, use `/hooks` in Codex to review and trust the new hook. In each agent’s next interactive session, verify that the status bar and wrap-up notice appear.
5. 🤖 Run `python3 -m unittest discover -s tests -v` to test the kit with a temporary profile.
6. 🧠 With the `session-handoff` skill, ask for a "handoff" before clearing the session. It saves the summary in `handoffs/history/` and the index in `handoffs/latest.md`, and a new Claude or Codex session picks up from there.

The status bar updates in the terminal. Notices stay in the session history. For a long-running task, you can use `CONTINUAR.md` in the task's own folder to record where to pick up.

The idle session notice is separate from this kit. After an hour of inactivity, the cache expires and the notice reminds you that your handoff is already saved, so you can resume with `/clear` and `/prime`. The notice comes from `hook-longrun` in the [execucao-longa](https://github.com/linnoff88-dev/execucao-longa#sess%C3%A3o-parada-h%C3%A1-xh-o-cache-venceu--n%C3%A3o-%C3%A9-erro) project and currently works only in Claude Code. Install it from that project.
