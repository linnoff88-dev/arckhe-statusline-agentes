# Statusline Agentes

[![Statusline Agentes](guia/assets/banner-en.jpg)](https://inematds.github.io/statusline-agentes/guia/en/)

[PT](README.md) · **EN** · [ES](README.es.md) · [Guide](https://inematds.github.io/statusline-agentes/guia/en/)

## What it is

See the Codex context window and usage limits while it works. At the end of a task, see what got done, what comes next, what needs your reply, and whether you can close the terminal.

The status bar uses native Codex fields. The notice reads the same rule file that Claude uses through `hook-longrun`. Claude continues to manage its existing status bar and hook through its own configuration.

## Start with your AI assistant

> Read the Statusline Agentes project, explain what the status bar shows, and check whether I can use the same wrap-up rule in Claude and Codex. Before changing any files, tell me what you plan to change and wait for my approval. Start with a test profile.

---

## Roadmap

1. See the project, model, reasoning effort, context, and limits in the Codex status bar.
2. Read the wrap-up notice to see what comes next and whether you need to act.
3. Edit the shared rule and check the format in a new session with each agent.

The [Playbook](PLAYBOOK.md) shows how to install, test, and restore the configuration. The kit is in this repository.

The Playbook is in Portuguese.

## Technical setup

Use Linux, Python 3.11 or later, and the Codex CLI. Choose the same rule file that Claude already uses, or follow the [Playbook](PLAYBOOK.md) to set up the shared rule. From the root of this kit, run the commands below with your own rule file path.

```bash
python3 instalar.py --regra /caminho/para/avisos-terminal.md
python3 -m unittest discover -s tests -v
```

If Codex prompts you, review the hook with `/hooks`. The installer preserves any status bar fields you've already configured.

## The process from start to finish

1. 🧠 Make sure you have Python 3.11+, the Codex CLI, and the rule from the `execucao-longa` repository. If an existing Claude installation loads the rule from a different path, choose one file that both agents can use.
2. 🧠 From the project root, run `python3 instalar.py --regra /caminho/para/avisos-terminal.md`. Use `--codex-home` to specify the profile folder. The default is `~/.codex`.
3. ⚙️ The installer configures the status bar if the profile still uses the defaults and registers a `SessionStart` hook. The links it creates point to the code in this repository and to the shared rule.
4. 🧠 On a fresh installation, use `/hooks` in Codex to review and trust the new hook. In the next interactive session, check the status bar and the wrap-up notice.
5. 🤖 Run `python3 -m unittest discover -s tests -v` to test the kit with a temporary profile.

The status bar updates in the terminal. Notices stay in the session history. For a long-running task, you can use `CONTINUAR.md` in the task's own folder to record where to pick up.
